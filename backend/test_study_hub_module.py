import sys
import io
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.db.base
from app.api.v1.study_hub import FlashcardGenerateRequest, QuizGenerateRequest
from app.core.config import settings
from app.core.security import get_current_user
from app.db.base_class import Base
from app.db.session import get_db
from app.services.document_processor import split_into_chunks
from app.services import rag_service
from app.services import recommendation_service, study_tools_service
from app.models.user import User


def test_flashcard_generation_count_is_bounded():
    assert FlashcardGenerateRequest().count == 10
    assert FlashcardGenerateRequest(count=50).count == 50
    try:
        FlashcardGenerateRequest(count=51)
        raise AssertionError("count=51 should fail")
    except ValidationError:
        pass


def test_quiz_generation_settings_are_bounded():
    assert QuizGenerateRequest().difficulty == "medium"
    assert QuizGenerateRequest(question_count=20, difficulty="hard").question_count == 20
    try:
        QuizGenerateRequest(question_count=0)
        raise AssertionError("question_count=0 should fail")
    except ValidationError:
        pass
    try:
        QuizGenerateRequest(difficulty="impossible")
        raise AssertionError("invalid difficulty should fail")
    except ValidationError:
        pass


def test_chunking_preserves_text_and_rejects_empty_input():
    text = "First concept. " * 100
    chunks = split_into_chunks(text, chunk_size=300, overlap=50)
    assert chunks
    assert all(chunk.strip() for chunk in chunks)
    assert split_into_chunks("   \n") == []


def test_rag_without_llm_returns_retrieved_passages(monkeypatch):
    class Resource:
        title = "Search Notes"

    class Chunk:
        resource_id = "resource-id"
        chunk_index = 0
        content = "Best-first search expands the most promising node first."
        resource = Resource()

    monkeypatch.setattr(
        rag_service,
        "retrieve_relevant_chunks",
        lambda *args, **kwargs: [(Chunk(), 0.9)],
    )
    monkeypatch.setattr(
        rag_service,
        "_call_llm",
        lambda *args, **kwargs: "AI answer generation is unavailable — no API key configured.",
    )

    result = rag_service.generate_rag_answer(
        "How does best-first search work?",
        db=None,
        user_id="test-user",
        include_web=False,
    )

    assert result["context_used"] is True
    assert len(result["sources"]) == 1
    assert "Best-first search expands" in result["answer"]
    assert "Relevant passages" in result["answer"]
    assert "Groq API key" not in result["answer"]


def test_internet_search_parses_real_duckduckgo_results():
    html = """
    <div class="result">
      <a class="result__a" href="https://duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fsearch">
        Search result title
      </a>
      <a class="result__snippet">A result from the internet.</a>
    </div>
    """

    results = rag_service._parse_duckduckgo_results(html, num_results=4)

    assert results == [{
        "title": "Search result title",
        "snippet": "A result from the internet.",
        "url": "https://example.com/search",
        "source": "DuckDuckGo",
        "type": "web",
    }]


def test_internet_search_parses_wikipedia_fallback_results():
    results = rag_service._parse_wikipedia_results(
        {
            "query": {
                "search": [{
                    "title": "Best-first search",
                    "snippet": "A <span class=\"searchmatch\">search</span> algorithm.",
                }]
            }
        },
        num_results=3,
    )

    assert results == [{
        "title": "Best-first search",
        "snippet": "A search algorithm.",
        "url": "https://en.wikipedia.org/wiki/Best-first_search",
        "source": "Wikipedia",
        "type": "web",
    }]


def test_study_hub_end_to_end_without_ai_keys(monkeypatch, tmp_path):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = session_factory()
    user = User(
        id=uuid4(),
        email="study-hub-test@example.invalid",
        hashed_password="test-hash",
        full_name="Study Hub Test",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(
        study_tools_service,
        "_call_llm",
        lambda *args, **kwargs: "AI answer generation is unavailable — no API key configured.",
    )
    monkeypatch.setattr(recommendation_service, "_llm_recommendations", lambda *args, **kwargs: [])
    monkeypatch.setattr(recommendation_service.settings, "YOUTUBE_API_KEY", "")

    from app.api.v1.study_hub import router

    app = FastAPI()
    app.include_router(router, prefix="/api/v1/study")
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db

    from docx import Document

    document = Document()
    document.add_paragraph(
        "A graph is a data structure made of vertices and edges."
    )
    document.add_paragraph(
        "Breadth first search explores neighboring vertices before moving to deeper levels."
    )
    document.add_paragraph(
        "A queue stores discovered vertices while the algorithm searches."
    )
    document.add_paragraph(
        "A tree is a connected graph that contains no cycles."
    )
    file_bytes = io.BytesIO()
    document.save(file_bytes)

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/study/resources/upload",
                files={
                    "file": (
                        "study-notes.docx",
                        file_bytes.getvalue(),
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                },
                data={"title": "Study Notes", "subject": "Computer Science"},
            )
            assert response.status_code == 200
            resource = response.json()
            assert resource["processing_status"] == "completed"

            resource_id = resource["id"]
            detail = client.get(f"/api/v1/study/resources/{resource_id}").json()
            assert detail["chunk_count"] > 0

            search = client.post(
                "/api/v1/study/rag/search",
                json={
                    "question": "What does breadth first search explore?",
                    "resource_id": resource_id,
                    "include_web": False,
                },
            )
            assert search.status_code == 200
            assert search.json()["sources"]

            summary = client.post(f"/api/v1/study/resources/{resource_id}/summary")
            assert summary.status_code == 200
            assert "offline" in summary.json()["summary"].lower()

            cards = client.post(
                f"/api/v1/study/resources/{resource_id}/flashcards",
                json={"count": 5},
            )
            assert cards.status_code == 200
            assert cards.json()["count"] > 0

            quiz = client.post(
                f"/api/v1/study/resources/{resource_id}/quiz",
                json={"question_count": 3, "difficulty": "medium"},
            )
            assert quiz.status_code == 200
            questions = quiz.json()["questions"]
            assert questions

            attempt = client.post(
                f"/api/v1/study/quizzes/{quiz.json()['id']}/submit",
                json={
                    "answers": {q["id"]: q["correct_answer"] for q in questions},
                    "time_taken_seconds": 30,
                },
            )
            assert attempt.status_code == 200
            assert attempt.json()["percentage"] == 100

            recommendations = client.get(
                "/api/v1/study/recommendations",
                params={"topic": "Graph Search", "types": "youtube,course,book"},
            )
            assert recommendations.status_code == 200
            recs = recommendations.json()["recommendations"]
            assert {item["type"] for item in recs} == {"youtube", "course", "book"}

            deleted = client.delete(f"/api/v1/study/resources/{resource_id}")
            assert deleted.status_code == 200
            assert client.get("/api/v1/study/resources").json() == []
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()
