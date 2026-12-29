"""
AI Tutor API
Endpoints:
  POST   /tutor/chat                   — send a message (creates/continues conversation)
  GET    /tutor/conversations           — list all conversations
  GET    /tutor/conversations/{id}      — get messages in a conversation
  DELETE /tutor/conversations/{id}      — delete a conversation
  POST   /tutor/feedback/{message_id}   — submit helpful/not-helpful feedback
"""
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.learning_event import LearningEvent, MistakeRecord
from app.models.tutor import TutorConversation
from app.schemas.tutor import (
    ConversationCreate,
    ConversationUpdate,
    LearningMemoryResponse,
    MessageFeedback,
    RevisionSuggestion,
    WeakTopicItem,
)
from app.services.ai_service import detect_weak_topics, generate_revision_suggestions
from app.services import tutor_service

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Schemas ──────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    subject: Optional[str] = None
    topic: Optional[str] = None
    resource_id: Optional[str] = None   # pin to a specific uploaded document


class FeedbackRequest(BaseModel):
    was_helpful: bool
    feedback_text: Optional[str] = None


# ── Routes ───────────────────────────────────────────────────────────────────

@router.post("/chat")
def chat(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    user_name = current_user.full_name or current_user.email.split("@")[0]

    result = tutor_service.chat(
        db=db,
        user_id=current_user.id,
        user_name=user_name,
        message=req.message.strip(),
        conversation_id=req.conversation_id,
        subject=req.subject,
        topic=req.topic,
        resource_id=req.resource_id,
    )

    db.add(LearningEvent(
        user_id=current_user.id,
        event_type="question_asked",
        subject=req.subject,
        topic=req.topic,
    ))
    existing_topics = [
        row.topic for row in db.query(MistakeRecord).filter(
            MistakeRecord.user_id == current_user.id,
            MistakeRecord.resolved == "False",
        ).all() if row.topic
    ]
    detected_topics = detect_weak_topics(
        [{"role": "user", "content": req.message.strip()}],
        existing_topics,
    )
    for topic in detected_topics:
        if topic in existing_topics:
            continue
        record = db.query(MistakeRecord).filter(
            MistakeRecord.user_id == current_user.id,
            MistakeRecord.topic == topic,
        ).first()
        if record:
            record.occurrence_count += 1
            record.last_occurred = datetime.utcnow()
            record.resolved = "False"
        else:
            db.add(MistakeRecord(
                user_id=current_user.id,
                subject=req.subject,
                topic=topic,
                mistake_type="uncertainty",
                description=f"Expressed uncertainty about {topic}",
            ))
    db.commit()
    messages = tutor_service.get_conversation_messages(
        db, current_user.id, result["conversation_id"]
    )
    serialized_messages = [
        {
            "id": str(message.id),
            "role": message.role,
            "content": message.content,
            "context_sources": message.context_sources or [],
            "was_helpful": message.was_helpful,
            "created_at": message.created_at.isoformat(),
        }
        for message in messages[-2:]
    ]
    result["user_message"] = serialized_messages[0] if len(serialized_messages) >= 2 else None
    result["assistant_message"] = serialized_messages[-1] if serialized_messages else None
    result["weak_topics_updated"] = detected_topics
    return result


@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    convs = tutor_service.list_conversations(db, current_user.id)
    return [
        {
            "id": str(c.id),
            "title": c.title,
            "subject": c.subject,
            "topic": c.topic,
            "message_count": len(c.messages),
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat() if c.updated_at else c.created_at.isoformat(),
        }
        for c in convs
    ]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == current_user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = tutor_service.get_conversation_messages(db, current_user.id, conversation_id)
    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "subject": conversation.subject,
        "topic": conversation.topic,
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
        "message_count": len(messages),
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "context_sources": m.context_sources or [],
                "was_helpful": m.was_helpful,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
    }


@router.post("/conversations", status_code=201)
def create_conversation(
    payload: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = tutor_service.get_or_create_conversation(
        db,
        current_user.id,
        subject=payload.subject,
        topic=payload.topic,
        title=payload.title,
    )
    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "subject": conversation.subject,
        "topic": conversation.topic,
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
        "message_count": 0,
    }


@router.patch("/conversations/{conversation_id}")
def update_conversation(
    conversation_id: str,
    payload: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == current_user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if payload.title is not None:
        conversation.title = payload.title
    if payload.subject is not None:
        conversation.subject = payload.subject
    if payload.topic is not None:
        conversation.topic = payload.topic
    db.commit()
    db.refresh(conversation)
    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "subject": conversation.subject,
        "topic": conversation.topic,
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
        "message_count": len(conversation.messages),
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ok = tutor_service.delete_conversation(db, current_user.id, conversation_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"message": "Conversation deleted"}


@router.post("/feedback/{message_id}")
def submit_feedback(
    message_id: str,
    req: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ok = tutor_service.submit_feedback(
        db, current_user.id, message_id, req.was_helpful, req.feedback_text
    )
    if not ok:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Feedback recorded"}


@router.post("/messages/{message_id}/feedback")
def submit_legacy_feedback(
    message_id: str,
    req: MessageFeedback,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ok = tutor_service.submit_feedback(
        db, current_user.id, message_id, req.was_helpful, req.feedback_text
    )
    if not ok:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Feedback recorded"}


@router.get("/memory", response_model=LearningMemoryResponse)
def get_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    weak_rows = (
        db.query(MistakeRecord)
        .filter(
            MistakeRecord.user_id == current_user.id,
            MistakeRecord.resolved == "False",
        )
        .order_by(MistakeRecord.occurrence_count.desc())
        .limit(10)
        .all()
    )
    total_questions = db.query(LearningEvent).filter(
        LearningEvent.user_id == current_user.id,
        LearningEvent.event_type == "question_asked",
    ).count()
    weak_topics = [
        WeakTopicItem(
            topic=row.topic,
            subject=row.subject,
            occurrence_count=row.occurrence_count,
            last_occurred=row.last_occurred or row.created_at,
        )
        for row in weak_rows
        if row.topic
    ]
    suggestions = generate_revision_suggestions([item.topic for item in weak_topics])
    return LearningMemoryResponse(
        weak_topics=weak_topics,
        revision_suggestions=[RevisionSuggestion(**item) for item in suggestions],
        total_questions_asked=total_questions,
        topics_mastered=max(0, total_questions // 10 - len(weak_rows)),
    )


@router.delete("/memory/weak-topics/{topic}", status_code=204)
def dismiss_weak_topic(
    topic: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.query(MistakeRecord).filter(
        MistakeRecord.user_id == current_user.id,
        MistakeRecord.topic == topic,
    ).first()
    if record:
        record.resolved = "True"
        db.commit()
