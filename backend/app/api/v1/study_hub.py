"""
Study Hub API — matches the patterns of coding.py / career.py:
- UUID primary keys
- Pydantic v2 BaseModel schemas inline
- Depends(get_current_user) + Depends(get_db) on every protected route
- Services imported directly (not via __init__)
"""

import os
import hashlib
import logging
import mimetypes
import re
from pathlib import PureWindowsPath
from pathlib import PurePosixPath
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Literal

from app.core.config import settings
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.learning_resource import LearningResource, DocumentChunk
from app.models.flashcard import Flashcard, FlashcardProgress
from app.models.quiz import Quiz, QuizAttempt

from app.services.document_processor import extract_text, split_into_chunks, parse_page_number
from app.services.rag_service import embed_chunks
from app.services.hybrid_search_service import search_user_files, suggest_user_files
from app.services.study_tools_service import generate_summary, generate_flashcards, generate_quiz
from app.services.recommendation_service import get_recommendations

logger = logging.getLogger(__name__)
router = APIRouter()

ALLOWED_TYPES = {
    "pdf", "docx", "pptx", "png", "jpg", "jpeg", "bmp", "tiff", "tif", "webp", "gif",
    "txt", "md", "json", "csv", "log", "xml", "html", "css", "sql", "yaml", "yml",
    "toml", "ini", "py", "js", "jsx", "ts", "tsx", "java", "c", "h", "cpp", "hpp",
    "cs", "go", "rs", "rb", "php", "sh", "bat", "ps1",
}


# ---------------------------------------------------------------------------
# Pydantic schemas (inline — same style as career.py)
# ---------------------------------------------------------------------------

class RAGSearchRequest(BaseModel):
    question: str
    resource_id: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)


class FlashcardGenerateRequest(BaseModel):
    count: int = Field(default=10, ge=1, le=50)


class QuizGenerateRequest(BaseModel):
    question_count: int = Field(default=5, ge=1, le=20)
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class QuizSubmitRequest(BaseModel):
    answers: dict          # {question_id: selected_answer}
    time_taken_seconds: Optional[int] = None


class FlashcardReviewRequest(BaseModel):
    was_correct: bool


# ---------------------------------------------------------------------------
# Helper — serialize a resource to dict
# ---------------------------------------------------------------------------

def _resource_dict(resource: LearningResource, chunk_count: int = 0) -> dict:
    return {
        "id": str(resource.id),
        "title": resource.title,
        "resource_type": resource.resource_type,
        "subject": resource.subject,
        "topic": resource.topic,
        "file_size": resource.file_size,
        "processing_status": resource.processing_status,
        "error_message": resource.error_message,
        "summary": resource.summary,
        "created_at": resource.created_at.isoformat(),
        "file_modified_at": resource.file_modified_at.isoformat() if resource.file_modified_at else None,
        "chunk_count": chunk_count,
    }


def _embedding_context(resource: LearningResource) -> str:
    parts = [
        f"Title: {resource.title}",
        f"File: {os.path.basename(resource.file_path or '')}",
    ]
    if resource.subject:
        parts.append(f"Subject: {resource.subject}")
    if resource.topic:
        parts.append(f"Topic: {resource.topic}")
    return "\n".join(parts)


def _file_sha256(file_path: str) -> str:
    digest = hashlib.sha256()
    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------------------
# Upload
# ---------------------------------------------------------------------------

@router.post("/resources/upload")
async def upload_resource(
    file: UploadFile = File(...),
    title: str = Form(...),
    subject: str = Form(default=""),
    topic: str = Form(default=""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ext = (file.filename or "").rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_TYPES)}"
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit"
        )

    upload_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id))
    os.makedirs(upload_dir, exist_ok=True)
    raw_filename = file.filename or "uploaded-file"
    safe_filename = PureWindowsPath(PurePosixPath(raw_filename).name).name
    safe_filename = safe_filename.replace("\x00", "").strip() or "uploaded-file"
    stored_filename = f"{uuid.uuid4()}-{safe_filename}"
    file_path = os.path.join(upload_dir, stored_filename)
    with open(file_path, "wb") as f:
        f.write(content)

    resource = LearningResource(
        user_id=current_user.id,
        title=title,
        resource_type=ext,
        file_path=file_path,
        file_size=len(content),
        content_hash=hashlib.sha256(content).hexdigest(),
        file_modified_at=datetime.fromtimestamp(os.path.getmtime(file_path)),
        subject=subject or None,
        topic=topic or None,
        processing_status="processing",
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)

    # Process synchronously — reliable on all platforms
    try:
        text = extract_text(file_path, ext)
        resource.content = text

        chunks_text = split_into_chunks(text)
        chunk_objs = []
        for idx, chunk_text in enumerate(chunks_text):
            chunk = DocumentChunk(
                resource_id=resource.id,
                chunk_index=idx,
                content=chunk_text,
                page_number=parse_page_number(chunk_text),
            )
            db.add(chunk)
            chunk_objs.append(chunk)
        db.flush()

        embed_chunks(chunk_objs, context=_embedding_context(resource))
        resource.processing_status = "completed"
        resource.error_message = None
        db.commit()
        db.refresh(resource)
        logger.info(f"Resource {resource.id} processed: {len(chunk_objs)} chunks.")

    except Exception as e:
        logger.exception(f"Processing failed for {resource.id}: {e}")
        resource.processing_status = "failed"
        resource.error_message = str(e)
        db.commit()

    return {
        "id": str(resource.id),
        "title": resource.title,
        "resource_type": resource.resource_type,
        "file_size": resource.file_size,
        "processing_status": resource.processing_status,
        "message": (
            "File uploaded and processed."
            if resource.processing_status == "completed" and (
                (resource.content or "").strip()
                or ext not in {"png", "jpg", "jpeg", "bmp", "tiff", "tif", "webp", "gif"}
            )
            else "Image uploaded for in-app viewing; no readable text was detected."
            if resource.processing_status == "completed" and ext in {"png", "jpg", "jpeg", "bmp", "tiff", "tif", "webp", "gif"}
            else f"Processing failed: {resource.error_message}"
        ),
    }


# ---------------------------------------------------------------------------
# List / Get / Delete / Reprocess
# ---------------------------------------------------------------------------

@router.get("/resources")
def list_resources(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resources = db.query(LearningResource).filter(
        LearningResource.user_id == current_user.id
    ).order_by(LearningResource.created_at.desc()).all()

    result = []
    for r in resources:
        chunk_count = db.query(DocumentChunk).filter(
            DocumentChunk.resource_id == r.id
        ).count()
        result.append(_resource_dict(r, chunk_count))
    return result


@router.get("/resources/{resource_id}")
def get_resource(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    chunk_count = db.query(DocumentChunk).filter(
        DocumentChunk.resource_id == resource.id
    ).count()
    return _resource_dict(resource, chunk_count)


@router.get("/resources/{resource_id}/file")
def get_resource_file(
    resource_id: str,
    download: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
        LearningResource.processing_status == "completed",
    ).first()
    if not resource or not resource.file_path or not os.path.isfile(resource.file_path):
        raise HTTPException(status_code=404, detail="File not found")

    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", resource.title).strip(" .")
    filename = safe_title or "study-material"
    extension = f".{resource.resource_type.lstrip('.').lower()}"
    if not filename.lower().endswith(extension):
        filename += extension

    return FileResponse(
        path=resource.file_path,
        media_type=mimetypes.guess_type(filename)[0] or "application/octet-stream",
        filename=filename,
        content_disposition_type="attachment" if download else "inline",
    )


@router.get("/resources/{resource_id}/preview")
def preview_resource_text(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
        LearningResource.processing_status == "completed",
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Material not found")
    if not resource.content or not resource.content.strip():
        raise HTTPException(status_code=422, detail="No readable text is available for this material")

    return {
        "title": resource.title,
        "resource_type": resource.resource_type,
        "content": resource.content,
    }


@router.post("/resources/{resource_id}/access")
def record_resource_access(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
        LearningResource.processing_status == "completed",
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    resource.access_count = (resource.access_count or 0) + 1
    resource.last_accessed_at = datetime.utcnow()
    db.commit()
    return {"access_count": resource.access_count}


@router.delete("/resources/{resource_id}")
def delete_resource(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    if resource.file_path and os.path.exists(resource.file_path):
        try:
            os.remove(resource.file_path)
        except Exception:
            pass

    db.delete(resource)
    db.commit()
    return {"message": "Resource deleted successfully"}


@router.post("/resources/{resource_id}/process")
def trigger_processing(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    if not resource.file_path:
        raise HTTPException(status_code=400, detail="Resource file path is missing")

    try:
        content_hash = _file_sha256(resource.file_path)
        if resource.processing_status == "completed" and resource.content_hash == content_hash:
            return {"message": "File is unchanged; existing index kept.", "unchanged": True}

        resource.processing_status = "processing"
        resource.content_hash = content_hash
        resource.file_modified_at = datetime.fromtimestamp(os.path.getmtime(resource.file_path))
        db.commit()

        text = extract_text(resource.file_path, resource.resource_type)
        resource.content = text
        db.query(DocumentChunk).filter(DocumentChunk.resource_id == resource.id).delete()
        db.commit()

        chunks_text = split_into_chunks(text)
        chunk_objs = []
        for idx, chunk_text in enumerate(chunks_text):
            chunk = DocumentChunk(
                resource_id=resource.id,
                chunk_index=idx,
                content=chunk_text,
                page_number=parse_page_number(chunk_text),
            )
            db.add(chunk)
            chunk_objs.append(chunk)
        db.flush()
        embed_chunks(chunk_objs, context=_embedding_context(resource))
        resource.processing_status = "completed"
        resource.error_message = None
        db.commit()
        return {"message": f"Processing complete. {len(chunk_objs)} chunks created."}
    except Exception as e:
        resource.processing_status = "failed"
        resource.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


# ---------------------------------------------------------------------------
# RAG Search
# ---------------------------------------------------------------------------

@router.post("/rag/search")
def rag_search(
    request: RAGSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        return search_user_files(
            query_text=request.question,
            db=db,
            user_id=str(current_user.id),
            resource_id=request.resource_id,
            limit=request.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/rag/suggestions")
def rag_search_suggestions(
    prefix: str = Query(min_length=2, max_length=64),
    resource_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return {
        "suggestions": suggest_user_files(
            prefix=prefix,
            db=db,
            user_id=str(current_user.id),
            resource_id=resource_id,
        )
    }


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

@router.post("/resources/{resource_id}/summary")
def get_summary(
    resource_id: str,
    regenerate: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    summary_fallback_markers = (
        "AI answer generation is unavailable",
        "AI summarization needs",
    )
    if (
        resource.summary
        and not regenerate
        and not any(marker in resource.summary for marker in summary_fallback_markers)
    ):
        return {"summary": resource.summary, "cached": True}

    if resource.processing_status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Resource processing not complete yet. Wait for status 'completed'."
        )

    summary = generate_summary(resource)
    resource.summary = summary
    db.commit()
    return {"summary": summary, "cached": False}


# ---------------------------------------------------------------------------
# Flashcards
# ---------------------------------------------------------------------------

@router.post("/resources/{resource_id}/flashcards")
def create_flashcards(
    resource_id: str,
    request: FlashcardGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    if resource.processing_status != "completed":
        raise HTTPException(status_code=400, detail="Resource processing not complete")

    flashcards = generate_flashcards(resource, db, current_user.id, request.count)

    return {
        "count": len(flashcards),
        "flashcards": [
            {
                "id": str(fc.id),
                "front": fc.front,
                "back": fc.back,
                "difficulty": fc.difficulty,
                "subject": fc.subject,
                "topic": fc.topic,
                "created_at": fc.created_at.isoformat(),
            }
            for fc in flashcards
        ],
    }


@router.get("/resources/{resource_id}/flashcards")
def list_flashcards(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    flashcards = db.query(Flashcard).filter(
        Flashcard.resource_id == resource.id,
        Flashcard.user_id == current_user.id,
    ).order_by(Flashcard.created_at.desc()).all()

    return [
        {
            "id": str(fc.id),
            "front": fc.front,
            "back": fc.back,
            "difficulty": fc.difficulty,
            "subject": fc.subject,
            "topic": fc.topic,
            "created_at": fc.created_at.isoformat(),
        }
        for fc in flashcards
    ]


# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------

@router.post("/resources/{resource_id}/quiz")
def create_quiz(
    resource_id: str,
    request: QuizGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    if resource.processing_status != "completed":
        raise HTTPException(status_code=400, detail="Resource processing not complete")

    quiz = generate_quiz(resource, db, current_user.id, request.question_count, request.difficulty)
    if not quiz:
        raise HTTPException(status_code=500, detail="Failed to generate quiz. Try again.")

    return {
        "id": str(quiz.id),
        "title": quiz.title,
        "subject": quiz.subject,
        "topic": quiz.topic,
        "difficulty": quiz.difficulty,
        "time_limit_minutes": quiz.time_limit_minutes,
        "question_count": len(quiz.questions),
        "questions": [
            {
                "id": str(q.id),
                "question_text": q.question_text,
                "options": q.options,
                "correct_answer": q.correct_answer,
                "explanation": q.explanation,
                "points": q.points,
            }
            for q in quiz.questions
        ],
        "created_at": quiz.created_at.isoformat(),
    }


@router.get("/adaptive/dashboard")
def get_adaptive_dashboard(
    resource_id: str = Query(..., description="Learning resource selected for adaptive learning"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.utcnow()
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
        LearningResource.processing_status == "completed",
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Selected material not found")

    resources = [resource]

    topics = []
    for resource in resources:
        flashcards = db.query(Flashcard).filter(
            Flashcard.resource_id == resource.id,
            Flashcard.user_id == current_user.id,
        ).all()

        card_reviews = 0
        card_correct = 0
        due_cards = 0
        for flashcard in flashcards:
            progress = flashcard.progress
            if progress:
                card_reviews += progress.times_reviewed or 0
                card_correct += progress.times_correct or 0
                if progress.next_review and progress.next_review <= now:
                    due_cards += 1

        card_accuracy = (
            round(card_correct / card_reviews * 100, 1)
            if card_reviews > 0 else None
        )

        quizzes = db.query(Quiz).filter(
            Quiz.resource_id == resource.id,
            Quiz.user_id == current_user.id,
        ).all()
        quiz_attempts = []
        for quiz in quizzes:
            quiz_attempts.extend(
                db.query(QuizAttempt).filter(
                    QuizAttempt.quiz_id == quiz.id,
                    QuizAttempt.user_id == current_user.id,
                ).all()
            )

        quiz_scores = [attempt.percentage for attempt in quiz_attempts if attempt.percentage is not None]
        quiz_average = round(sum(quiz_scores) / len(quiz_scores), 1) if quiz_scores else None

        if card_accuracy is not None and quiz_average is not None:
            overall_accuracy = round(card_accuracy * 0.45 + quiz_average * 0.55, 1)
        else:
            overall_accuracy = card_accuracy if card_accuracy is not None else quiz_average

        evidence_count = (1 if card_reviews > 0 else 0) + len(quiz_attempts)
        if overall_accuracy is not None and overall_accuracy < 70:
            status = "weak"
        elif overall_accuracy is not None and overall_accuracy >= 85 and evidence_count >= 2:
            status = "mastered"
        elif overall_accuracy is not None:
            status = "learning"
        else:
            status = "learning"

        if status == "weak":
            action_type = "quiz" if due_cards == 0 else "cards"
            action_label = "Take focused quiz" if action_type == "quiz" else f"Review {due_cards} due cards"
        elif status == "mastered":
            action_type = "quiz"
            action_label = "Quick knowledge check"
        elif due_cards > 0:
            action_type = "cards"
            action_label = f"Review {due_cards} due cards"
        elif len(flashcards) > 0:
            action_type = "cards"
            action_label = "Start a flashcard review"
        else:
            action_type = "quiz"
            action_label = "Take a quiz"

        topics.append({
            "resource_id": str(resource.id),
            "title": resource.topic or resource.subject or resource.title,
            "resource_title": resource.title,
            "status": status,
            "overall_accuracy": overall_accuracy,
            "card_accuracy": card_accuracy,
            "quiz_average": quiz_average,
            "flashcard_count": len(flashcards),
            "due_cards": due_cards,
            "quiz_attempts": len(quiz_attempts),
            "recommendation": {
                "type": action_type,
                "label": action_label,
            },
        })

    status_order = {"weak": 0, "learning": 1, "mastered": 2}
    topics.sort(key=lambda item: (
        status_order[item["status"]],
        -(item["overall_accuracy"] if item["overall_accuracy"] is not None else 50),
        item["title"].lower(),
    ))

    weak = [item for item in topics if item["status"] == "weak"]
    learning = [item for item in topics if item["status"] == "learning"]
    mastered = [item for item in topics if item["status"] == "mastered"]

    return {
        "summary": {
            "total_topics": len(topics),
            "mastered": len(mastered),
            "learning": len(learning),
            "weak": len(weak),
            "due_cards": sum(item["due_cards"] for item in topics),
            "quiz_attempts": sum(item["quiz_attempts"] for item in topics),
        },
        "topics": topics,
        "recommended_next": (weak + learning + mastered)[:5],
    }


@router.get("/resources/{resource_id}/quizzes")
def list_quizzes(
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.user_id == current_user.id,
    ).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    quizzes = db.query(Quiz).filter(
        Quiz.resource_id == resource.id,
        Quiz.user_id == current_user.id,
    ).order_by(Quiz.created_at.desc()).all()

    return [
        {
            "id": str(q.id),
            "title": q.title,
            "subject": q.subject,
            "difficulty": q.difficulty,
            "question_count": len(q.questions),
            "time_limit_minutes": q.time_limit_minutes,
            "created_at": q.created_at.isoformat(),
        }
        for q in quizzes
    ]


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

@router.get("/recommendations")
def resource_recommendations(
    topic: str = Query(..., description="Topic to get recommendations for"),
    subject: str = Query(default=""),
    types: str = Query(default="youtube,course,book"),
    count: int = Query(default=8, ge=1, le=20),
    current_user: User = Depends(get_current_user),
):
    type_list = [t.strip() for t in types.split(",") if t.strip()]
    recommendations = get_recommendations(topic, subject, type_list, count)
    return {"topic": topic, "recommendations": recommendations}


# ---------------------------------------------------------------------------
# Quiz Attempt — submit answers & persist score
# ---------------------------------------------------------------------------

@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz_attempt(
    quiz_id: str,
    request: QuizSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import datetime

    quiz = db.query(Quiz).filter(
        Quiz.id == quiz_id,
        Quiz.user_id == current_user.id,
    ).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    correct = 0
    total = len(quiz.questions)
    question_results = []

    for q in quiz.questions:
        qid = str(q.id)
        selected = request.answers.get(qid, "")
        is_correct = selected == q.correct_answer
        if is_correct:
            correct += 1
        question_results.append({
            "question_id": qid,
            "selected": selected,
            "correct_answer": q.correct_answer,
            "is_correct": is_correct,
            "explanation": q.explanation,
        })

    percentage = round((correct / total) * 100, 1) if total > 0 else 0.0

    attempt = QuizAttempt(
        quiz_id=quiz.id,
        user_id=current_user.id,
        score=float(correct),
        max_score=float(total),
        percentage=percentage,
        answers=request.answers,
        time_taken_seconds=request.time_taken_seconds,
        started_at=datetime.utcnow(),
        completed_at=datetime.utcnow(),
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return {
        "attempt_id": str(attempt.id),
        "score": correct,
        "max_score": total,
        "percentage": percentage,
        "question_results": question_results,
        "passed": percentage >= 60,
    }


@router.get("/quizzes/{quiz_id}/attempts")
def get_quiz_attempts(
    quiz_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    quiz = db.query(Quiz).filter(
        Quiz.id == quiz_id,
        Quiz.user_id == current_user.id,
    ).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    attempts = db.query(QuizAttempt).filter(
        QuizAttempt.quiz_id == quiz_id,
        QuizAttempt.user_id == current_user.id,
    ).order_by(QuizAttempt.completed_at.desc()).all()

    return [
        {
            "id": str(a.id),
            "score": a.score,
            "max_score": a.max_score,
            "percentage": a.percentage,
            "time_taken_seconds": a.time_taken_seconds,
            "completed_at": a.completed_at.isoformat() if a.completed_at else None,
        }
        for a in attempts
    ]


# ---------------------------------------------------------------------------
# Flashcard Review — spaced repetition update
# ---------------------------------------------------------------------------

@router.post("/flashcards/{flashcard_id}/review")
def review_flashcard(
    flashcard_id: str,
    request: FlashcardReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import datetime, timedelta

    fc = db.query(Flashcard).filter(
        Flashcard.id == flashcard_id,
        Flashcard.user_id == current_user.id,
    ).first()
    if not fc:
        raise HTTPException(status_code=404, detail="Flashcard not found")

    progress = fc.progress
    if not progress:
        progress = FlashcardProgress(
            flashcard_id=fc.id,
            user_id=current_user.id,
            times_reviewed=0,
            times_correct=0,
            ease_factor=2,
            interval_days=1,
        )
        db.add(progress)

    progress.times_reviewed += 1
    if request.was_correct:
        progress.times_correct += 1

    # Simple SM-2-inspired interval update
    if request.was_correct:
        if progress.times_reviewed == 1:
            progress.interval_days = 1
        elif progress.times_reviewed == 2:
            progress.interval_days = 3
        else:
            progress.interval_days = round(progress.interval_days * max(1.3, progress.ease_factor))
        progress.ease_factor = min(progress.ease_factor + 1, 5)
    else:
        progress.interval_days = 1
        progress.ease_factor = max(progress.ease_factor - 1, 1)

    now = datetime.utcnow()
    progress.last_reviewed = now
    progress.next_review = now + timedelta(days=progress.interval_days)
    progress.updated_at = now

    db.commit()

    return {
        "flashcard_id": flashcard_id,
        "was_correct": request.was_correct,
        "next_review": progress.next_review.isoformat(),
        "interval_days": progress.interval_days,
        "times_reviewed": progress.times_reviewed,
        "accuracy": round(progress.times_correct / progress.times_reviewed * 100, 1),
    }
