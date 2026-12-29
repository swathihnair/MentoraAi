"""
Study tools: generate summaries, flashcards, and quizzes from a learning resource.
"""
import json
import logging
import re
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.learning_resource import LearningResource
from app.models.flashcard import Flashcard
from app.models.quiz import Quiz, QuizQuestion
from app.services.rag_service import _call_llm

logger = logging.getLogger(__name__)


def _get_resource_text(resource: LearningResource, max_chars: int = 8000) -> str:
    text = resource.content or ""
    if len(text) > max_chars:
        text = text[:max_chars] + "\n...[truncated]"
    return text


def _extract_json(raw: str):
    raw = re.sub(r"```(?:json)?", "", raw).replace("```", "")
    for start_char, end_char in [("[", "]"), ("{", "}")]:
        start = raw.find(start_char)
        end = raw.rfind(end_char)
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(raw[start:end + 1])
            except json.JSONDecodeError:
                continue
    return None


def generate_summary(resource: LearningResource) -> str:
    text = _get_resource_text(resource)
    if not text.strip():
        return "No content available to summarize."
    system = (
        "You are an expert educator. Create a clear, structured summary of the provided study material. "
        "Include key concepts, main topics, and important points. Use headings and bullet points."
    )
    user = f"Title: {resource.title}\n\nContent:\n{text}\n\nProvide a comprehensive summary."
    return _call_llm(system, user)


def generate_flashcards(
    resource: LearningResource,
    db: Session,
    user_id,          # UUID object from current_user.id
    count: int = 10,
) -> List[Flashcard]:
    count = max(1, min(count, 50))
    text = _get_resource_text(resource)
    if not text.strip():
        return []

    system = (
        "You are an expert educator creating study flashcards. "
        "Generate exactly the requested number of question-answer flashcard pairs in JSON array format. "
        'Each item must have: {"front": "question", "back": "answer", "difficulty": "easy|medium|hard"}. '
        "Make questions specific, educational, and varied in difficulty."
    )
    user = (
        f"Study material: {resource.title}\nSubject: {resource.subject or 'General'}\n\n"
        f"Content:\n{text}\n\nGenerate {count} flashcards as a JSON array."
    )

    raw = _call_llm(system, user)
    data = _extract_json(raw)

    flashcards = []
    if isinstance(data, list):
        for item in data[:count]:
            if not isinstance(item, dict):
                continue
            front = str(item.get("front", "")).strip()
            back = str(item.get("back", "")).strip()
            if not front or not back:
                continue
            fc = Flashcard(
                user_id=user_id,
                resource_id=resource.id,
                front=front,
                back=back,
                subject=resource.subject,
                topic=resource.topic,
                difficulty=item.get("difficulty", "medium"),
            )
            db.add(fc)
            flashcards.append(fc)
        db.commit()
        for fc in flashcards:
            db.refresh(fc)

    if not flashcards:
        logger.warning("Failed to parse flashcards from LLM response.")
    return flashcards


def generate_quiz(
    resource: LearningResource,
    db: Session,
    user_id,          # UUID object from current_user.id
    question_count: int = 5,
    difficulty: str = "medium",
) -> Optional[Quiz]:
    question_count = max(1, min(question_count, 20))
    if difficulty not in {"easy", "medium", "hard"}:
        difficulty = "medium"
    text = _get_resource_text(resource)
    if not text.strip():
        return None

    system = (
        "You are an expert educator creating a quiz. "
        "Generate multiple-choice questions in JSON array format. "
        'Each item must have: {"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], '
        '"correct_answer": "A) ...", "explanation": "..."}. '
        "Make sure correct_answer exactly matches one of the options."
    )
    user = (
        f"Study material: {resource.title}\nSubject: {resource.subject or 'General'}\nDifficulty: {difficulty}\n\n"
        f"Content:\n{text}\n\nGenerate {question_count} multiple-choice questions as a JSON array."
    )

    raw = _call_llm(system, user)
    data = _extract_json(raw)

    if not isinstance(data, list) or not data:
        logger.warning("Failed to parse quiz questions from LLM response.")
        return None

    quiz = Quiz(
        user_id=user_id,
        resource_id=resource.id,
        title=f"Quiz: {resource.title}",
        subject=resource.subject,
        topic=resource.topic,
        difficulty=difficulty,
        time_limit_minutes=question_count * 2,
    )
    db.add(quiz)
    db.flush()

    for item in data[:question_count]:
        if not isinstance(item, dict):
            continue
        question_text = str(item.get("question", "")).strip()
        options = item.get("options", [])
        correct = str(item.get("correct_answer", "")).strip()
        explanation = str(item.get("explanation", "")).strip()
        if not question_text or not correct:
            continue
        q = QuizQuestion(
            quiz_id=quiz.id,
            question_text=question_text,
            question_type="mcq",
            options=options,
            correct_answer=correct,
            explanation=explanation,
            points=1,
        )
        db.add(q)

    db.commit()
    db.refresh(quiz)
    return quiz
