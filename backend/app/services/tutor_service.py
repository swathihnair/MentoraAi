"""
AI Tutor Service — Groq-powered conversational study assistant.

Features:
- Multi-turn conversation with persistent history
- Syllabus / subject / topic context awareness
- Uses uploaded RAG documents as reference when available
- Weak-topic detection from quiz/flashcard history
- Groq llama-3.3-70b-versatile as primary model (fallback chain identical to rag_service)
"""
import logging
from typing import List, Optional, Dict
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.tutor import TutorConversation, TutorMessage
from app.models.learning_resource import LearningResource, DocumentChunk
from app.services.rag_service import retrieve_relevant_chunks, _call_llm

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------

def _build_system_prompt(
    subject: Optional[str],
    topic: Optional[str],
    doc_context: str = "",
    user_name: str = "Student",
) -> str:
    base = (
        f"You are Mentora AI, a friendly and expert academic tutor helping {user_name}. "
        "Your goal is to explain concepts clearly, answer doubts, give examples, and guide the "
        "student step-by-step. Keep answers concise but complete. Use numbered steps, bullet "
        "points, or code blocks where helpful. Never give the answer outright for practice "
        "problems — guide the student to arrive at it themselves."
    )

    context_parts = []
    if subject:
        context_parts.append(f"Subject: {subject}")
    if topic:
        context_parts.append(f"Current topic: {topic}")
    if context_parts:
        base += "\n\n" + " | ".join(context_parts)

    if doc_context:
        base += (
            "\n\nThe student has uploaded study materials. Use the following excerpts as your "
            "primary reference when answering. Cite the source document name when relevant.\n\n"
            f"--- STUDY MATERIAL CONTEXT ---\n{doc_context}\n--- END CONTEXT ---"
        )

    return base


# ---------------------------------------------------------------------------
# Retrieve document context for a question
# ---------------------------------------------------------------------------

def _get_doc_context(
    question: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    max_chars: int = 3000,
) -> str:
    try:
        chunks = retrieve_relevant_chunks(question, db, user_id, resource_id, top_k=3)
        if not chunks:
            return ""
        parts = []
        for chunk, score in chunks:
            if score < 0.2:
                continue
            label = chunk.resource.title if chunk.resource else "uploaded material"
            parts.append(f"[From '{label}', relevance {score:.0%}]\n{chunk.content[:800]}")
        combined = "\n\n".join(parts)
        return combined[:max_chars]
    except Exception as e:
        logger.warning(f"Doc context retrieval failed: {e}")
        return ""


# ---------------------------------------------------------------------------
# Create / get conversation
# ---------------------------------------------------------------------------

def get_or_create_conversation(
    db: Session,
    user_id,
    conversation_id: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    title: Optional[str] = None,
) -> TutorConversation:
    if conversation_id:
        conv = db.query(TutorConversation).filter(
            TutorConversation.id == conversation_id,
            TutorConversation.user_id == user_id,
        ).first()
        if conv:
            return conv

    conv = TutorConversation(
        user_id=user_id,
        subject=subject,
        topic=topic,
        title=title or (f"{subject} — {topic}" if subject and topic else subject or topic or "New Chat"),
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def list_conversations(db: Session, user_id) -> List[TutorConversation]:
    return (
        db.query(TutorConversation)
        .filter(TutorConversation.user_id == user_id)
        .order_by(TutorConversation.updated_at.desc())
        .limit(30)
        .all()
    )


def get_conversation_messages(
    db: Session, user_id, conversation_id: str
) -> List[TutorMessage]:
    conv = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == user_id,
    ).first()
    if not conv:
        return []
    return (
        db.query(TutorMessage)
        .filter(TutorMessage.conversation_id == conversation_id)
        .order_by(TutorMessage.created_at.asc())
        .all()
    )


def delete_conversation(db: Session, user_id, conversation_id: str) -> bool:
    conv = db.query(TutorConversation).filter(
        TutorConversation.id == conversation_id,
        TutorConversation.user_id == user_id,
    ).first()
    if not conv:
        return False
    db.delete(conv)
    db.commit()
    return True


# ---------------------------------------------------------------------------
# Main chat function
# ---------------------------------------------------------------------------

def chat(
    db: Session,
    user_id,
    user_name: str,
    message: str,
    conversation_id: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    resource_id: Optional[str] = None,
) -> Dict:
    # 1. Get or create conversation
    conv = get_or_create_conversation(
        db, user_id, conversation_id, subject, topic
    )

    # 2. Update subject/topic on conversation if provided
    if subject and not conv.subject:
        conv.subject = subject
    if topic and not conv.topic:
        conv.topic = topic
    db.flush()

    # 3. Retrieve relevant document chunks
    doc_context = _get_doc_context(message, db, str(user_id), resource_id)

    # 4. Build system prompt
    system = _build_system_prompt(
        subject=conv.subject,
        topic=conv.topic,
        doc_context=doc_context,
        user_name=user_name,
    )

    # 5. Build message history (last 10 turns to stay within context window)
    history = get_conversation_messages(db, user_id, str(conv.id))
    llm_messages = [{"role": "system", "content": system}]
    for msg in history[-20:]:  # last 20 messages = 10 turns
        if msg.role in ("user", "assistant"):
            llm_messages.append({"role": msg.role, "content": msg.content})
    llm_messages.append({"role": "user", "content": message})

    # 6. Call LLM
    answer = _call_llm_with_history(llm_messages)

    # 7. Persist user message + assistant reply
    user_msg = TutorMessage(
        conversation_id=conv.id,
        role="user",
        content=message,
        context_sources=[{"type": "user_input"}],
    )
    db.add(user_msg)

    sources_used = []
    if doc_context:
        sources_used.append({"type": "document", "note": "RAG context used"})

    assistant_msg = TutorMessage(
        conversation_id=conv.id,
        role="assistant",
        content=answer,
        context_sources=sources_used,
    )
    db.add(assistant_msg)

    # Update conversation timestamp
    from datetime import datetime
    conv.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(assistant_msg)

    return {
        "conversation_id": str(conv.id),
        "conversation_title": conv.title,
        "message_id": str(assistant_msg.id),
        "answer": answer,
        "sources_used": sources_used,
        "subject": conv.subject,
        "topic": conv.topic,
    }


# ---------------------------------------------------------------------------
# LLM caller — accepts full message array (supports history)
# ---------------------------------------------------------------------------

def _call_llm_with_history(messages: List[Dict]) -> str:
    if settings.GROQ_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(
                api_key=settings.GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1",
            )
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.4,
                max_tokens=1200,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"Groq tutor call failed: {e}")

    if settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.4,
                max_tokens=1200,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"OpenAI tutor call failed: {e}")

    return (
        "⚠️ AI tutor is unavailable — no API key configured.\n\n"
        "Add your **GROQ_API_KEY** to `backend/.env` to enable the tutor.\n"
        "Get a free key at https://console.groq.com"
    )


# ---------------------------------------------------------------------------
# Submit message feedback
# ---------------------------------------------------------------------------

def submit_feedback(
    db: Session,
    user_id,
    message_id: str,
    was_helpful: bool,
    feedback_text: Optional[str] = None,
) -> bool:
    msg = db.query(TutorMessage).filter(TutorMessage.id == message_id).first()
    if not msg:
        return False
    # Verify ownership via conversation
    conv = db.query(TutorConversation).filter(
        TutorConversation.id == msg.conversation_id,
        TutorConversation.user_id == user_id,
    ).first()
    if not conv:
        return False
    msg.was_helpful = was_helpful
    msg.feedback_text = feedback_text
    db.commit()
    return True
