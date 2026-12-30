"""
Study tools: generate summaries, flashcards, and quizzes from a learning resource.
"""
import json
import logging
import re
from collections import Counter
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.learning_resource import LearningResource
from app.models.flashcard import Flashcard
from app.models.quiz import Quiz, QuizQuestion
from app.services.rag_service import _call_llm

logger = logging.getLogger(__name__)

_STOPWORDS = {
    "about", "after", "again", "also", "and", "are", "because", "been", "before",
    "being", "between", "both", "could", "does", "during", "each", "from", "have",
    "into", "more", "most", "other", "over", "same", "some", "such", "than", "that",
    "their", "there", "these", "they", "this", "those", "through", "under", "very",
    "what", "when", "where", "which", "while", "with", "would", "your",
}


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


def _extract_sentences(text: str) -> List[str]:
    text = re.sub(r"\[(?:Page|Slide)\s+\d+\]", " ", text, flags=re.IGNORECASE)
    segments = re.split(r"(?<=[.!?])\s+|\n+", text)
    sentences = []
    seen = set()
    for segment in segments:
        sentence = re.sub(r"^[\s•*\-]+", "", segment).strip()
        words = re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        key = sentence.casefold()
        if len(words) >= 5 and len(sentence) >= 25 and key not in seen:
            sentences.append(sentence)
            seen.add(key)
    return sentences


def _summary_fallback(text: str) -> str:
    sentences = _extract_sentences(text)
    if not sentences:
        return "The uploaded material does not contain enough readable text to summarize."

    frequencies = Counter(
        word.lower()
        for sentence in sentences
        for word in re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        if len(word) > 2 and word.lower() not in _STOPWORDS
    )
    ranked = []
    for index, sentence in enumerate(sentences):
        words = [
            word.lower()
            for word in re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
            if len(word) > 2 and word.lower() not in _STOPWORDS
        ]
        score = sum(frequencies[word] for word in words) / max(len(words) ** 0.5, 1)
        ranked.append((score, -index, sentence))

    selected = {sentence for _, _, sentence in sorted(ranked, reverse=True)[: min(8, len(ranked))]}
    ordered = [sentence for sentence in sentences if sentence in selected]
    return "## Extractive summary (offline)\n\n" + "\n".join(f"- {sentence}" for sentence in ordered)


def _keyword_for_sentence(sentence: str, frequencies: Counter) -> Optional[str]:
    words = {
        word.lower()
        for word in re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        if len(word) >= 4 and word.lower() not in _STOPWORDS
    }
    if not words:
        return None
    return min(words, key=lambda word: (frequencies[word], -len(word), word))


def _fallback_flashcard_items(text: str, count: int) -> List[dict]:
    sentences = _extract_sentences(text)
    frequencies = Counter(
        word.lower()
        for sentence in sentences
        for word in re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        if len(word) >= 4 and word.lower() not in _STOPWORDS
    )
    items = []
    for sentence in sentences:
        keyword = _keyword_for_sentence(sentence, frequencies)
        if not keyword:
            continue
        definition = re.match(
            r"^(.{2,80}?)\s+(?:is defined as|refers to|means|denotes|is|are)\s+(.+)$",
            sentence,
            flags=re.IGNORECASE,
        )
        if definition and len(definition.group(1).split()) <= 8:
            front = f"What does {definition.group(1).strip()} mean?"
            back = definition.group(2).strip()
        else:
            front = f"According to the notes, what is stated about {keyword}?"
            back = sentence
        items.append({
            "front": front,
            "back": back,
            "difficulty": ("easy", "medium", "hard")[len(items) % 3],
        })
        if len(items) >= count:
            break
    return items


def _fallback_quiz_items(text: str, count: int) -> List[dict]:
    sentences = _extract_sentences(text)
    frequencies = Counter(
        word.lower()
        for sentence in sentences
        for word in re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        if len(word) >= 4 and word.lower() not in _STOPWORDS
    )
    questions = []
    for sentence in sentences:
        keyword = _keyword_for_sentence(sentence, frequencies)
        if not keyword:
            continue
        answer = sentence[:280].strip()
        options = [answer]
        for other in sentences:
            if other == sentence or keyword in other.lower():
                continue
            option = other[:280].strip()
            if option not in options:
                options.append(option)
            if len(options) == 4:
                break
        if len(options) == 1:
            options.append("This information is not stated in the uploaded material.")
        questions.append({
            "question": f'Which statement in the uploaded material mentions "{keyword}"?',
            "options": options,
            "correct_answer": answer,
            "explanation": f'This statement is quoted from "{sentence[:80]}".',
        })
        if len(questions) >= count:
            break
    return questions


def generate_summary(resource: LearningResource) -> str:
    text = _get_resource_text(resource)
    if not text.strip():
        return "No content available to summarize."
    system = (
        "You are an expert educator. Create a clear, structured summary of the provided study material. "
        "Include key concepts, main topics, and important points. Use headings and bullet points."
    )
    user = f"Title: {resource.title}\n\nContent:\n{text}\n\nProvide a comprehensive summary."
    summary = _call_llm(system, user)
    if not summary or "no api key configured" in summary.lower():
        return _summary_fallback(text)
    return summary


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
                difficulty=item.get("difficulty", "medium")
                if item.get("difficulty") in {"easy", "medium", "hard"}
                else "medium",
            )
            db.add(fc)
            flashcards.append(fc)

    if not flashcards:
        logger.info("Using extractive flashcards because no valid AI flashcards were returned.")
        for item in _fallback_flashcard_items(text, count):
            fc = Flashcard(
                user_id=user_id,
                resource_id=resource.id,
                front=item["front"],
                back=item["back"],
                subject=resource.subject,
                topic=resource.topic,
                difficulty=item["difficulty"],
            )
            db.add(fc)
            flashcards.append(fc)
    if flashcards:
        db.commit()
        for fc in flashcards:
            db.refresh(fc)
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

    valid_questions = []
    if isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            question = str(item.get("question", "")).strip()
            options = item.get("options", [])
            if not isinstance(options, list):
                continue
            options = [str(option).strip() for option in options if str(option).strip()]
            correct = str(item.get("correct_answer", "")).strip()
            if question and correct and correct in options:
                valid_questions.append({
                    "question": question,
                    "options": options,
                    "correct_answer": correct,
                    "explanation": str(item.get("explanation", "")).strip(),
                })
            if len(valid_questions) >= question_count:
                break

    if not valid_questions:
        logger.info("Using extractive quiz questions because no valid AI questions were returned.")
        valid_questions = _fallback_quiz_items(text, question_count)
    if not valid_questions:
        return None

    quiz = Quiz(
        user_id=user_id,
        resource_id=resource.id,
        title=f"Quiz: {resource.title}",
        subject=resource.subject,
        topic=resource.topic,
        difficulty=difficulty,
        time_limit_minutes=len(valid_questions) * 2,
    )
    db.add(quiz)
    db.flush()

    for item in valid_questions:
        q = QuizQuestion(
            quiz_id=quiz.id,
            question_text=item["question"],
            question_type="mcq",
            options=item["options"],
            correct_answer=item["correct_answer"],
            explanation=item["explanation"],
            points=1,
        )
        db.add(q)

    db.commit()
    db.refresh(quiz)
    return quiz
