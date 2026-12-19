"""Module 1 – AI Tutor & Adaptive Learning Memory endpoints."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.tutor import TutorConversation, TutorMessage
from app.models.learning_event import LearningEvent, MistakeRecord
from app.schemas.tutor import (
    ChatRequest, ChatResponse,
    ConversationCreate, ConversationDetail, ConversationResponse, ConversationUpdate,
    LearningMemoryResponse, MessageFeedback, MessageResponse,
    RevisionSuggestion, WeakTopicItem,
)
from app.services.ai_service import (
    build_system_prompt, generate_response,
    detect_weak_topics, generate_revision_suggestions,
)

router = APIRouter()


# ── helpers ───────────────────────────────────────────────────────────────────

def _profile(db: Session, user_id) -> Optional[StudentProfile]:
    return db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()


def _convo_out(c: TutorConversation) -> ConversationResponse:
    return ConversationResponse(
        id=c.id, title=c.title, subject=c.subject, topic=c.topic,
        created_at=c.created_at, updated_at=c.updated_at,
        message_count=len(c.messages),
    )


def _msg_out(m: TutorMessage) -> MessageResponse:
    return MessageResponse(
        id=m.id, role=m.role, content=m.content,
        created_at=m.created_at, was_helpful=m.was_helpful,
    )


def _weak_topics(db: Session, user_id) -> List[str]:
    rows = (db.query(MistakeRecord)
            .filter(MistakeRecord.user_id == user_id, MistakeRecord.resolved == "False")
            .order_by(MistakeRecord.occurrence_count.desc()).limit(10).all())
    return [r.topic for r in rows if r.topic]


# ── Chat ──────────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest,
               current_user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    prof = _profile(db, current_user.id)
    style = prof.explanation_style if prof else "balanced"
    name = (current_user.full_name or "Student").split()[0]

    # Resolve or create conversation
    if payload.conversation_id:
        convo = db.query(TutorConversation).filter(
            TutorConversation.id == payload.conversation_id,
            TutorConversation.user_id == current_user.id).first()
        if not convo:
            raise HTTPException(404, "Conversation not found")
    else:
        auto_title = payload.message[:60] + ("…" if len(payload.message) > 60 else "")
        convo = TutorConversation(user_id=current_user.id, title=auto_title,
                                  subject=payload.subject, topic=payload.topic)
        db.add(convo)
        db.flush()

    # Persist user message
    user_msg = TutorMessage(conversation_id=convo.id, role="user", content=payload.message)
    db.add(user_msg)
    db.flush()

    # Build history for the AI (sorted, excluding the message we just added)
    history = [{"role": m.role, "content": m.content}
               for m in sorted(convo.messages, key=lambda x: x.created_at)
               if m.id != user_msg.id]
    history.append({"role": "user", "content": payload.message})

    weak = _weak_topics(db, current_user.id)
    system = build_system_prompt(name, payload.subject or convo.subject,
                                 payload.topic or convo.topic, style, weak)
    ai_text = generate_response(history, system, style)

    # Persist assistant message
    asst_msg = TutorMessage(conversation_id=convo.id, role="assistant", content=ai_text)
    db.add(asst_msg)

    # Track learning event
    db.add(LearningEvent(user_id=current_user.id, event_type="question_asked",
                         subject=payload.subject or convo.subject,
                         topic=payload.topic or convo.topic))

    # Weak topic detection
    all_msgs = [{"role": m.role, "content": m.content} for m in convo.messages]
    all_msgs.append({"role": "user", "content": payload.message})
    updated_weak = detect_weak_topics(all_msgs, weak)

    for t in updated_weak:
        if t not in weak:
            existing = db.query(MistakeRecord).filter(
                MistakeRecord.user_id == current_user.id,
                MistakeRecord.topic == t).first()
            if existing:
                existing.occurrence_count += 1
                existing.last_occurred = datetime.utcnow()
            else:
                db.add(MistakeRecord(user_id=current_user.id,
                                     subject=payload.subject or convo.subject,
                                     topic=t, mistake_type="uncertainty",
                                     description=f"Expressed uncertainty about {t}"))

    convo.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user_msg)
    db.refresh(asst_msg)

    return ChatResponse(conversation_id=convo.id,
                        user_message=_msg_out(user_msg),
                        assistant_message=_msg_out(asst_msg),
                        weak_topics_updated=updated_weak)


# ── Conversations ─────────────────────────────────────────────────────────────

@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(current_user: User = Depends(get_current_user),
                             db: Session = Depends(get_db)):
    rows = (db.query(TutorConversation)
            .filter(TutorConversation.user_id == current_user.id)
            .order_by(TutorConversation.updated_at.desc()).all())
    return [_convo_out(c) for c in rows]


@router.post("/conversations", response_model=ConversationResponse, status_code=201)
async def create_conversation(payload: ConversationCreate,
                              current_user: User = Depends(get_current_user),
                              db: Session = Depends(get_db)):
    c = TutorConversation(user_id=current_user.id,
                          title=payload.title or "New Conversation",
                          subject=payload.subject, topic=payload.topic)
    db.add(c)
    db.commit()
    db.refresh(c)
    return _convo_out(c)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: uuid.UUID,
                           current_user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)):
    c = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == current_user.id).first()
    if not c:
        raise HTTPException(404, "Conversation not found")
    msgs = sorted(c.messages, key=lambda m: m.created_at)
    return ConversationDetail(id=c.id, title=c.title, subject=c.subject, topic=c.topic,
                              created_at=c.created_at, updated_at=c.updated_at,
                              message_count=len(msgs),
                              messages=[_msg_out(m) for m in msgs])


@router.patch("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(conversation_id: uuid.UUID, payload: ConversationUpdate,
                              current_user: User = Depends(get_current_user),
                              db: Session = Depends(get_db)):
    c = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == current_user.id).first()
    if not c:
        raise HTTPException(404, "Conversation not found")
    if payload.title is not None:
        c.title = payload.title
    if payload.subject is not None:
        c.subject = payload.subject
    if payload.topic is not None:
        c.topic = payload.topic
    db.commit()
    db.refresh(c)
    return _convo_out(c)


@router.delete("/conversations/{conversation_id}", status_code=204)
async def delete_conversation(conversation_id: uuid.UUID,
                              current_user: User = Depends(get_current_user),
                              db: Session = Depends(get_db)):
    c = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == current_user.id).first()
    if not c:
        raise HTTPException(404, "Conversation not found")
    db.delete(c)
    db.commit()


# ── Message feedback ──────────────────────────────────────────────────────────

@router.post("/messages/{message_id}/feedback", response_model=MessageResponse)
async def message_feedback(message_id: uuid.UUID, payload: MessageFeedback,
                           current_user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)):
    msg = (db.query(TutorMessage).join(TutorConversation)
           .filter(TutorMessage.id == message_id,
                   TutorConversation.user_id == current_user.id).first())
    if not msg:
        raise HTTPException(404, "Message not found")
    msg.was_helpful = payload.was_helpful
    msg.feedback_text = payload.feedback_text
    db.commit()
    db.refresh(msg)
    return _msg_out(msg)


# ── Learning memory ───────────────────────────────────────────────────────────

@router.get("/memory", response_model=LearningMemoryResponse)
async def get_memory(current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    weak_rows = (db.query(MistakeRecord)
                 .filter(MistakeRecord.user_id == current_user.id,
                         MistakeRecord.resolved == "False")
                 .order_by(MistakeRecord.occurrence_count.desc()).limit(10).all())
    total_q = (db.query(LearningEvent)
               .filter(LearningEvent.user_id == current_user.id,
                       LearningEvent.event_type == "question_asked").count())
    weak_items = [WeakTopicItem(topic=r.topic, subject=r.subject,
                                occurrence_count=r.occurrence_count,
                                last_occurred=r.last_occurred or r.created_at)
                  for r in weak_rows]
    suggestions_raw = generate_revision_suggestions([w.topic for w in weak_items])
    return LearningMemoryResponse(
        weak_topics=weak_items,
        revision_suggestions=[RevisionSuggestion(**s) for s in suggestions_raw],
        total_questions_asked=total_q,
        topics_mastered=max(0, total_q // 10 - len(weak_rows)),
    )


@router.delete("/memory/weak-topics/{topic}", status_code=204)
async def dismiss_weak_topic(topic: str,
                             current_user: User = Depends(get_current_user),
                             db: Session = Depends(get_db)):
    r = db.query(MistakeRecord).filter(
        MistakeRecord.user_id == current_user.id,
        MistakeRecord.topic == topic).first()
    if r:
        r.resolved = "True"
        db.commit()
