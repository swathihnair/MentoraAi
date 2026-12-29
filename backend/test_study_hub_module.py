import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pydantic import ValidationError

from app.api.v1.study_hub import FlashcardGenerateRequest, QuizGenerateRequest
from app.services.document_processor import split_into_chunks
from app.services import rag_service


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
