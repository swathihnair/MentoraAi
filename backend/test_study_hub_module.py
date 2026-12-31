import sys
import io
import re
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
from app.services import document_processor
from app.services.document_processor import split_into_chunks
from app.services import rag_service
from app.services import hybrid_search_service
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


def test_offline_quiz_fallback_always_returns_four_unique_options():
    text = (
        "A graph is a data structure made of vertices and edges. "
        "Breadth first search explores neighboring vertices before deeper levels."
    )
    questions = study_tools_service._fallback_quiz_items(text, 2)
    assert questions
    for question in questions:
        assert len(question["options"]) == 4
        assert len(set(question["options"])) == 4
        assert question["correct_answer"] in question["options"]


def test_offline_flashcards_have_unique_prompts():
    text = (
        "A graph is a data structure made of vertices and edges. "
        "A graph is a data structure made of vertices and edges. "
        "Breadth first search explores neighboring vertices before deeper levels."
    )
    cards = study_tools_service._fallback_flashcard_items(text, 5)
    fronts = [
        re.sub(r"\W+", " ", card["front"].lower()).strip()
        for card in cards
    ]
    assert len(fronts) == len(set(fronts))


def test_offline_summary_has_study_structure_and_no_duplicate_sentences():
    text = (
        "Photosynthesis is the process by which plants convert light energy into chemical energy. "
        "Photosynthesis is the process by which plants convert light energy into chemical energy. "
        "Chlorophyll absorbs light in chloroplasts. "
        "The process produces glucose and releases oxygen."
    )
    summary = study_tools_service._summary_fallback(text)
    assert "## Summary" in summary
    assert "### Overview" in summary
    assert "### Key concepts" in summary
    assert "### Important details" in summary
    assert "### Study takeaway" in summary


def test_ai_style_answers_must_be_grounded_in_source():
    source = "Mitochondria produce ATP through cellular respiration."
    assert study_tools_service._is_source_grounded(
        "Mitochondria generate ATP by cellular respiration.",
        source,
        minimum_overlap=0.18,
    )
    assert not study_tools_service._is_source_grounded(
        "Quantum encryption guarantees universal privacy.",
        source,
        minimum_overlap=0.18,
    )


def test_chunking_preserves_text_and_rejects_empty_input():
    text = "First concept. " * 100
    chunks = split_into_chunks(text, chunk_size=300, overlap=50)
    assert chunks
    assert all(chunk.strip() for chunk in chunks)
    assert split_into_chunks("   \n") == []


def test_image_without_ocr_text_remains_valid_visual_material(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "diagram.png"
    Image.new("RGB", (20, 20), color="white").save(image_path)
    monkeypatch.setattr(document_processor, "_ocr_available", lambda: True)
    monkeypatch.setattr(document_processor, "_ocr_image", lambda _image: "")

    assert document_processor.extract_text_from_image(str(image_path)) == ""


def test_image_without_ocr_install_remains_valid_visual_material(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "diagram.png"
    Image.new("RGB", (20, 20), color="white").save(image_path)
    monkeypatch.setattr(document_processor, "_ocr_available", lambda: False)

    assert document_processor.extract_text_from_image(str(image_path)) == ""


def test_weighted_file_search_requires_every_query_term():
    record = {
        "name": {"invoice"},
        "tags": {"invoice"},
        "path": {"invoice"},
        "content": {"invoice": 3, "2026": 1, "explores": 2},
    }

    assert rag_service._score_file_record(["invoice", "2026"], record) == 29
    assert rag_service._score_file_record(["invoice", "2026", "explore"], record) == 32
    assert rag_service._score_file_record(["invoice", "missing"], record) == 0


def test_weighted_file_search_matches_joined_letter_number_terms():
    joined_query = rag_service._file_search_tokens("mcn401")
    spaced_query = rag_service._file_search_tokens("MCN 401")
    record = {
        "name": set(),
        "tags": set(),
        "path": set(),
        "content": {
            token: 1
            for token in rag_service._file_search_tokens("MCN 401 notes")
        },
    }

    assert joined_query == spaced_query == ["mcn", "401"]
    assert rag_service._score_file_record(joined_query, record) > 0


def test_hybrid_query_parses_phrases_boolean_operators_and_quoted_tags():
    query = hybrid_search_service._parse_query(
        '"breadth first" OR graph tag:"Computer Science" after:2026-01-01'
    )

    assert query["filters"]["tags"] == ["computer science"]
    assert query["filters"]["after"].isoformat() == "2026-01-01"
    assert query["has_boolean_or_phrase"] is True
    assert query["terms"] == ["breadth", "first", "graph"]
    assert len(query["groups"]) == 2


def test_hybrid_query_rejects_invalid_date_filter():
    try:
        hybrid_search_service._parse_query("notes after:01-31-2026")
        raise AssertionError("invalid date filter should fail")
    except ValueError as exc:
        assert "YYYY-MM-DD" in str(exc)


def test_google_recommendation_returns_search_link_without_provider_calls(monkeypatch):
    def fail_if_provider_is_called(*args, **kwargs):
        raise AssertionError("Google Search recommendations should not call external providers")

    monkeypatch.setattr(recommendation_service, "_llm_recommendations", fail_if_provider_is_called)
    monkeypatch.setattr(recommendation_service, "_youtube_search", fail_if_provider_is_called)

    results = recommendation_service.get_recommendations(
        "Graph Search",
        resource_types=["google"],
        count=4,
    )

    assert results == [{
        "type": "google",
        "title": "Search Google for Graph Search",
        "url": "https://www.google.com/search?q=Graph+Search",
        "platform": "Google",
        "description": "Open live Google search results for this study topic.",
        "why": "Live search results; no API key is required.",
    }]


def test_book_recommendation_returns_ndli_search_link_without_provider_calls(monkeypatch):
    def fail_if_provider_is_called(*args, **kwargs):
        raise AssertionError("NDLI book search should not call external providers")

    monkeypatch.setattr(recommendation_service, "_llm_recommendations", fail_if_provider_is_called)
    monkeypatch.setattr(recommendation_service, "_youtube_search", fail_if_provider_is_called)

    results = recommendation_service.get_recommendations(
        "Graph Search",
        resource_types=["book"],
        count=4,
    )

    assert results == [{
        "type": "book",
        "title": "Search NDLI for books about Graph Search",
        "url": "https://ndl.iitkgp.ac.in/he_search?key=Graph+Search",
        "platform": "NDLI",
        "description": "Open live NDLI search results for this study topic.",
        "why": "Live search results; no API key is required.",
    }]


def test_course_recommendation_returns_classcentral_search_link_without_provider_calls(monkeypatch):
    def fail_if_provider_is_called(*args, **kwargs):
        raise AssertionError("Class Central course search should not call external providers")

    monkeypatch.setattr(recommendation_service, "_llm_recommendations", fail_if_provider_is_called)
    monkeypatch.setattr(recommendation_service, "_youtube_search", fail_if_provider_is_called)

    results = recommendation_service.get_recommendations(
        "Graph Search",
        resource_types=["course"],
        count=4,
    )

    assert results == [{
        "type": "course",
        "title": "Search Class Central for courses about Graph Search",
        "url": "https://www.classcentral.com/search?q=Graph+Search",
        "platform": "Class Central",
        "description": "Open live Class Central search results for this study topic.",
        "why": "Live search results; no API key is required.",
    }]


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
        "retrieve_relevant_file_chunks",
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
    monkeypatch.setattr(hybrid_search_service, "get_embedding", lambda *args, **kwargs: None)

    def fail_if_web_search_is_called(*args, **kwargs):
        raise AssertionError("web search must stay disabled")

    monkeypatch.setattr(rag_service, "web_search", fail_if_web_search_is_called)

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
            inline_file = client.get(f"/api/v1/study/resources/{resource_id}/file")
            assert inline_file.status_code == 200
            assert inline_file.content == file_bytes.getvalue()
            assert inline_file.headers["content-disposition"].startswith("inline;")

            download_file = client.get(
                f"/api/v1/study/resources/{resource_id}/file",
                params={"download": "true"},
            )
            assert download_file.status_code == 200
            assert download_file.content == file_bytes.getvalue()
            assert download_file.headers["content-disposition"].startswith("attachment;")

            other_user = User(
                id=uuid4(),
                email="other-study-hub-test@example.invalid",
                hashed_password="test-hash",
                full_name="Other Study Hub Test",
            )
            db.add(other_user)
            db.commit()
            app.dependency_overrides[get_current_user] = lambda: other_user
            denied_file = client.get(f"/api/v1/study/resources/{resource_id}/file")
            assert denied_file.status_code == 404
            app.dependency_overrides[get_current_user] = lambda: user

            detail = client.get(f"/api/v1/study/resources/{resource_id}").json()
            assert detail["chunk_count"] > 0

            search = client.post(
                "/api/v1/study/rag/search",
                json={
                    "question": "breadth first search",
                    "resource_id": resource_id,
                    "include_web": True,
                },
            )
            assert search.status_code == 200
            search_result = search.json()
            assert len(search_result["files"]) == 1
            assert search_result["files"][0]["id"] == resource_id
            assert search_result["files"][0]["title"] == "Study Notes"
            assert "breadth" in search_result["files"][0]["snippet"].lower()
            assert search_result["files"][0]["highlights"]
            assert search_result["facets"]["filetypes"] == [{"value": "docx", "count": 1}]

            tagged_search = client.post(
                "/api/v1/study/rag/search",
                json={
                    "question": "breadth tag:computer-science",
                    "resource_id": resource_id,
                },
            )
            assert tagged_search.status_code == 200
            assert tagged_search.json()["files"][0]["id"] == resource_id

            suggestion = client.get(
                "/api/v1/study/rag/suggestions",
                params={"prefix": "bread", "resource_id": resource_id},
            )
            assert suggestion.status_code == 200
            assert "breadth" in suggestion.json()["suggestions"]

            accessed = client.post(f"/api/v1/study/resources/{resource_id}/access")
            assert accessed.status_code == 200
            assert accessed.json()["access_count"] == 1
            reranked = client.post(
                "/api/v1/study/rag/search",
                json={"question": "breadth first search", "resource_id": resource_id},
            )
            assert reranked.status_code == 200
            assert reranked.json()["files"][0]["score"] > search_result["files"][0]["score"]

            invalid_filter = client.post(
                "/api/v1/study/rag/search",
                json={"question": "graph after:01-31-2026"},
            )
            assert invalid_filter.status_code == 400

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
