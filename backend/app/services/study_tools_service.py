"""
Study tools: generate summaries, flashcards, and quizzes from a learning resource.
"""
import json
import logging
import re
import random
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


def _get_resource_text(resource: LearningResource, max_chars: int = 24000) -> str:
    text = resource.content or ""
    if len(text) > max_chars:
        # Preserve the beginning and end while representing evenly spaced middle sections.
        quarter = max_chars // 4
        source = text
        sections = [
            source[:quarter],
            source[len(source) // 3 - quarter // 2:len(source) // 3 + quarter // 2],
            source[2 * len(source) // 3 - quarter // 2:2 * len(source) // 3 + quarter // 2],
            source[-quarter:],
        ]
        text = "\n\n".join(sections) + "\n...[long material; representative sections retained]"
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


def _grounding_words(text: str) -> set:
    return {
        word.lower()
        for word in re.findall(r"[A-Za-z][A-Za-z0-9'-]{3,}", text)
        if word.lower() not in _STOPWORDS
    }


def _is_source_grounded(answer: str, source: str, minimum_overlap: float = 0.12) -> bool:
    answer_words = _grounding_words(answer)
    source_words = _grounding_words(source)
    if not answer_words or not source_words:
        return False
    overlap = len(answer_words & source_words) / max(len(answer_words), 1)
    return overlap >= minimum_overlap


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
        position_bonus = 1.25 if index < 2 else 1.0
        definition_bonus = 1.15 if re.search(
            r"\b(?:is|are|means|refers to|defined as|consists of|causes?|results? in)\b",
            sentence,
            re.IGNORECASE,
        ) else 1.0
        score = (
            sum(frequencies[word] for word in words)
            / max(len(words) ** 0.5, 1)
        ) * position_bonus * definition_bonus
        ranked.append((score, -index, sentence))

    selected = set()
    # Maximal marginal relevance: favor important sentences without selecting near-duplicates.
    candidates = sorted(ranked, reverse=True)
    selected_words = set()
    while candidates and len(selected) < min(8, len(sentences)):
        for candidate in candidates:
            _, _, sentence = candidate
            words = set(re.findall(r"[A-Za-z][A-Za-z'-]+", sentence.lower()))
            overlap = len(words & selected_words) / max(len(words), 1)
            if not selected or overlap < 0.55:
                selected.add(sentence)
                selected_words.update(words)
                candidates.remove(candidate)
                break
        else:
            break
    ordered = [sentence for sentence in sentences if sentence in selected]
    definitions = []
    details = []
    for sentence in ordered:
        if re.search(
            r"\b(?:is|are|means|refers to|defined as|consists of)\b",
            sentence,
            re.IGNORECASE,
        ):
            definitions.append(sentence)
        else:
            details.append(sentence)

    overview = ordered[0] if ordered else sentences[0]
    sections = ["## Summary", "", "### Overview", f"- {overview}", ""]
    if definitions:
        sections.extend(["### Key concepts"])
        sections.extend(f"- {sentence}" for sentence in definitions[:5])
        sections.append("")
    if details:
        sections.extend(["### Important details"])
        sections.extend(f"- {sentence}" for sentence in details[:5])
        sections.append("")
    sections.extend([
        "### Study takeaway",
        "- Connect these points to the examples and explanations in the source material.",
    ])
    return "\n".join(sections)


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
    seen_fronts = set()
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
        elif re.search(r"\b(?:causes?|produces?|results? in|leads? to)\b", sentence, re.IGNORECASE):
            front = f"What relationship involving {keyword} does the material explain?"
            back = sentence
        elif re.search(r"\b(?:consists of|contains|includes|comprises)\b", sentence, re.IGNORECASE):
            front = f"What does {keyword} consist of?"
            back = sentence
        else:
            front = f"Explain {keyword} using the material."
            back = sentence
        normalized_front = re.sub(r"\W+", " ", front.lower()).strip()
        if normalized_front in seen_fronts:
            continue
        seen_fronts.add(normalized_front)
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
        definition = re.match(
            r"^(.{2,80}?)\s+(?:is defined as|refers to|means|denotes|is|are)\s+(.+)$",
            sentence,
            flags=re.IGNORECASE,
        )
        if definition and len(definition.group(1).split()) <= 8:
            concept = definition.group(1).strip()
            answer = definition.group(2).strip()
            question = f"What does {concept} mean?"
        elif re.search(r"\b(?:causes?|produces?|results? in|leads? to)\b", sentence, re.IGNORECASE):
            answer = sentence
            question = f"What relationship involving {keyword} is described?"
        else:
            answer = sentence
            question = f"Which statement correctly explains {keyword}?"

        options = [answer[:280].strip()]
        for other in sentences:
            if other == sentence or keyword in other.lower():
                continue
            option = other[:280].strip()
            if option not in options:
                options.append(option)
            if len(options) == 4:
                break
        fillers = [
            "This information is not stated in the uploaded material.",
            "The notes define the opposite of this statement.",
            "No conclusion about this topic is supported by the notes.",
        ]
        for filler in fillers:
            if len(options) == 4:
                break
            if filler not in options:
                options.append(filler)
        options = options[:4]
        random.Random(re.sub(r"\W+", "", sentence.lower())[:64]).shuffle(options)
        correct_answer = answer[:280].strip()
        questions.append({
            "question": question,
            "options": options,
            "correct_answer": correct_answer,
            "explanation": f'The source states: "{sentence[:160]}"',
        })
        if len(questions) >= count:
            break
    return questions


def generate_summary(resource: LearningResource) -> str:
    text = _get_resource_text(resource)
    if not text.strip():
        return "No content available to summarize."
    system = (
        "You are an expert educator summarizing study material. "
        "Use only facts, examples, formulas, and conclusions explicitly supported by the content. "
        "Never invent facts or add outside knowledge. "
        "Write this exact structure: "
        "'## Summary', '### Overview', '### Key concepts', '### Important details', '### Study takeaway'. "
        "Use concise bullets, preserve technical terms and formulas exactly, "
        "state causal relationships clearly, and avoid generic or repetitive wording."
    )
    user = (
        f"Title: {resource.title}\nSubject: {resource.subject or 'General'}\nTopic: {resource.topic or 'Not specified'}\n\n"
        f"Source material:\n{text}\n\n"
        "Create a study-ready summary. Include the central thesis, essential concepts, "
        "important relationships, formulas or conditions where present, and one concise takeaway."
    )
    summary = _call_llm(system, user, temperature=0.2, max_tokens=2200)
    unavailable_markers = (
        "no api key configured",
        "ai answer generation is unavailable",
        "ai summarization needs",
        "unable to access",
        "provider error",
    )
    if not summary or any(marker in summary.lower() for marker in unavailable_markers):
        return _summary_fallback(text)
    cleaned = re.sub(r"^[\s\u200b]+|[\s\u200b]+$", "", summary)
    if len(cleaned) < 180:
        return _summary_fallback(text)
    required_sections = ("## Summary", "### Overview", "### Key concepts")
    if not all(section in cleaned for section in required_sections):
        cleaned = "## Summary\n\n" + cleaned
    if not _is_source_grounded(cleaned, text, minimum_overlap=0.18):
        return _summary_fallback(text)
    return cleaned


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
        "Make questions specific, educational, and varied in difficulty. "
        "Do not repeat the phrase 'according to the notes'; ask directly about the concept."
    )
    user = (
        f"Study material: {resource.title}\nSubject: {resource.subject or 'General'}\n\n"
        f"Content:\n{text}\n\nGenerate {count} flashcards as a JSON array."
    )

    raw = _call_llm(system, user, temperature=0.25, max_tokens=2400)
    data = _extract_json(raw)

    flashcards = []
    existing = db.query(Flashcard).filter(
        Flashcard.resource_id == resource.id,
        Flashcard.user_id == user_id,
    ).all()
    seen_fronts = {
        re.sub(r"\W+", " ", fc.front.lower()).strip()
        for fc in existing
    }
    if isinstance(data, list):
        for item in data[:count]:
            if not isinstance(item, dict):
                continue
            front = str(item.get("front", "")).strip()
            back = str(item.get("back", "")).strip()
            if not front or not back:
                continue
            if len(front) < 8 or len(front) > 220 or len(back) > 500:
                continue
            if re.search(r"\b(?:according to the notes|uploaded material|source document)\b", front, re.IGNORECASE):
                continue
            if not _is_source_grounded(back, text, minimum_overlap=0.20):
                continue
            normalized_front = re.sub(r"\W+", " ", front.lower()).strip()
            if normalized_front in seen_fronts:
                continue
            seen_fronts.add(normalized_front)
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

    if len(flashcards) < count:
        logger.info("Using extractive flashcards to complete the requested set.")
        for item in _fallback_flashcard_items(text, count - len(flashcards)):
            normalized_front = re.sub(r"\W+", " ", item["front"].lower()).strip()
            if normalized_front in seen_fronts:
                continue
            seen_fronts.add(normalized_front)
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
        "Every question must test one important fact, relationship, formula, or application from the source. "
        "Use plausible distractors that address the same topic, not generic, unrelated, or 'none of the above' choices. "
        "Do not ask about the document, phrasing, source, or notes. "
        "Make sure correct_answer exactly matches one option and the explanation cites the source concept."
    )
    user = (
        f"Study material: {resource.title}\nSubject: {resource.subject or 'General'}\nDifficulty: {difficulty}\n\n"
        f"Content:\n{text}\n\nGenerate {question_count} multiple-choice questions as a JSON array."
    )

    raw = _call_llm(system, user, temperature=0.2, max_tokens=3000)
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
            explanation = str(item.get("explanation", "")).strip()
            if len(options) != 4:
                continue
            if len(set(options)) != 4:
                continue
            if len(question) < 12 or len(question) > 220:
                continue
            if re.search(r"\b(?:uploaded material|the notes|source document|according to)\b", question, re.IGNORECASE):
                continue
            if correct and correct in options:
                if not _is_source_grounded(correct, text, minimum_overlap=0.18):
                    continue
                random.Random(re.sub(r"\W+", "", question.lower())[:64]).shuffle(options)
                valid_questions.append({
                    "question": question,
                    "options": options,
                    "correct_answer": correct,
                    "explanation": explanation or "This answer is supported by the study material.",
                })
            if len(valid_questions) >= question_count:
                break

    if len(valid_questions) < question_count:
        logger.info("Using extractive quiz questions to complete the requested set.")
        fallback = _fallback_quiz_items(text, question_count - len(valid_questions))
        seen = {
            re.sub(r"\W+", " ", item["question"].lower()).strip()
            for item in valid_questions
        }
        for item in fallback:
            key = re.sub(r"\W+", " ", item["question"].lower()).strip()
            if key not in seen:
                valid_questions.append(item)
                seen.add(key)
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
