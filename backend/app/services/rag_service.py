"""
RAG service: embeddings, retrieval, grounded answer generation, and web search.
"""
import json
import logging
import math
import urllib.request
import urllib.parse
from typing import List, Tuple, Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.learning_resource import DocumentChunk, LearningResource

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Cosine similarity
# ---------------------------------------------------------------------------

def _cosine_similarity(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------

def get_embedding(text: str) -> Optional[List[float]]:
    text = text.strip().replace("\n", " ")

    if settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(input=text, model=settings.EMBEDDING_MODEL)
            return response.data[0].embedding
        except Exception as e:
            logger.warning(f"OpenAI embedding failed: {e}")

    try:
        from sentence_transformers import SentenceTransformer
        _model = getattr(get_embedding, "_st_model", None)
        if _model is None:
            _model = SentenceTransformer("all-MiniLM-L6-v2")
            get_embedding._st_model = _model
        return _model.encode(text, normalize_embeddings=True).tolist()
    except ImportError:
        logger.warning("sentence-transformers not installed. Run: pip install sentence-transformers")

    return None


def embed_chunks(chunks: List[DocumentChunk]) -> None:
    for chunk in chunks:
        vec = get_embedding(chunk.content)
        if vec:
            chunk.embedding_json = json.dumps(vec)


# ---------------------------------------------------------------------------
# Document retrieval
# ---------------------------------------------------------------------------

def retrieve_relevant_chunks(
    query: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    top_k: int = 5,
) -> List[Tuple[DocumentChunk, float]]:
    query_vec = get_embedding(query)

    q = db.query(DocumentChunk).join(LearningResource).filter(
        LearningResource.user_id == user_id
    )
    if resource_id:
        q = q.filter(LearningResource.id == resource_id)

    if query_vec is None:
        keyword = query.lower()
        results = [(chunk, 1.0) for chunk in q.all() if keyword in chunk.content.lower()]
        return results[:top_k]

    scored = []
    for chunk in q.all():
        if not chunk.embedding_json:
            continue
        try:
            chunk_vec = json.loads(chunk.embedding_json)
            score = _cosine_similarity(query_vec, chunk_vec)
            scored.append((chunk, score))
        except Exception:
            continue

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# Web search
# ---------------------------------------------------------------------------

def web_search(query: str, num_results: int = 5) -> List[dict]:
    """
    Search the web for relevant results using DuckDuckGo Instant Answer API
    (no API key required) and return structured results.
    """
    results = []

    # Try DuckDuckGo Instant Answer API (free, no key needed)
    try:
        params = urllib.parse.urlencode({"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"})
        url = f"https://api.duckduckgo.com/?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "MentoraAI/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())

        # Abstract result
        if data.get("AbstractText"):
            results.append({
                "title": data.get("Heading", query),
                "snippet": data["AbstractText"][:300],
                "url": data.get("AbstractURL", ""),
                "source": data.get("AbstractSource", "Web"),
                "type": "web",
            })

        # Related topics
        for topic in data.get("RelatedTopics", [])[:4]:
            if isinstance(topic, dict) and topic.get("Text") and topic.get("FirstURL"):
                results.append({
                    "title": topic.get("Text", "")[:80],
                    "snippet": topic.get("Text", "")[:200],
                    "url": topic.get("FirstURL", ""),
                    "source": "DuckDuckGo",
                    "type": "web",
                })
    except Exception as e:
        logger.warning(f"DuckDuckGo search failed: {e}")

    # Fallback: use LLM to generate web suggestions if no results
    if not results:
        try:
            system = (
                "You are a helpful assistant. Given a study question, suggest 3-4 high-quality "
                "online resources (Wikipedia, Khan Academy, YouTube, official docs, etc.). "
                "Return a JSON array: [{\"title\": \"...\", \"snippet\": \"...\", \"url\": \"...\", \"source\": \"...\"}]"
            )
            user = f"Question: {query}\n\nSuggest 4 relevant online resources as a JSON array."
            raw = _call_llm(system, user)
            raw = raw[raw.find("["):raw.rfind("]") + 1]
            if raw:
                suggestions = json.loads(raw)
                for s in suggestions[:4]:
                    s["type"] = "web"
                    results.append(s)
        except Exception as e:
            logger.warning(f"LLM web suggestions failed: {e}")

    return results[:num_results]


# ---------------------------------------------------------------------------
# Main RAG answer (documents + web)
# ---------------------------------------------------------------------------

def generate_rag_answer(
    question: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    include_web: bool = True,
) -> dict:
    # 1. Retrieve from documents
    chunks = retrieve_relevant_chunks(question, db, user_id, resource_id)

    # 2. Web search (run in parallel context)
    web_results = []
    if include_web:
        web_results = web_search(question, num_results=4)

    # 3. Build document sources list
    doc_sources = []
    for chunk, score in chunks:
        doc_sources.append({
            "resource_id": str(chunk.resource_id),
            "title": chunk.resource.title if chunk.resource else "Unknown",
            "chunk_index": chunk.chunk_index,
            "relevance": round(score, 3),
            "excerpt": chunk.content[:200] + "..." if len(chunk.content) > 200 else chunk.content,
            "type": "document",
        })

    # 4. Generate answer
    if chunks:
        # Build context from document chunks
        parts = []
        for i, (chunk, score) in enumerate(chunks, 1):
            source_label = chunk.resource.title if chunk.resource else "uploaded material"
            parts.append(f"[Passage {i} from '{source_label}']\n{chunk.content}")
        doc_context = "\n\n---\n\n".join(parts)

        # Add web snippets to context if available
        web_context = ""
        if web_results:
            web_parts = []
            for i, r in enumerate(web_results[:3], 1):
                web_parts.append(f"[Web {i}: {r.get('title', '')}]\n{r.get('snippet', '')}")
            web_context = "\n\n" + "\n\n".join(web_parts)

        system = (
            "You are Mentora AI's Study Assistant. Answer the student's question using "
            "the provided study material passages as the primary source. "
            "You may also reference the web snippets to supplement. "
            "Be clear, accurate, and educational. Structure your answer well."
        )
        user_prompt = (
            f"Study material passages:\n{doc_context}"
            f"{web_context}\n\n"
            f"Student's question: {question}\n\n"
            "Provide a thorough answer. Cite document passages and web sources where relevant."
        )
        answer = _call_llm(system, user_prompt)
        context_used = True

    elif web_results:
        # No documents — answer from web only
        web_parts = [f"[{r.get('title', '')}]\n{r.get('snippet', '')}" for r in web_results]
        web_context = "\n\n".join(web_parts)

        system = (
            "You are Mentora AI's Study Assistant. The student has not uploaded documents yet. "
            "Answer using the web snippets below. Be clear and educational."
        )
        user_prompt = (
            f"Web search results:\n{web_context}\n\n"
            f"Student's question: {question}\n\n"
            "Answer the question based on the web results above."
        )
        answer = _call_llm(system, user_prompt)
        context_used = True

    else:
        answer = (
            "I couldn't find relevant content in your uploaded materials or the web. "
            "Try uploading study materials or rephrasing your question."
        )
        context_used = False

    return {
        "answer": answer,
        "sources": doc_sources,
        "web_results": web_results,
        "context_used": context_used,
    }


# ---------------------------------------------------------------------------
# LLM caller (Groq → OpenAI → Anthropic → fallback)
# ---------------------------------------------------------------------------

def _call_llm(system: str, user: str) -> str:
    if settings.GROQ_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=0.3,
                max_tokens=1500,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"Groq chat failed: {e}")

    if settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=0.3,
                max_tokens=1500,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"OpenAI chat failed: {e}")

    if settings.ANTHROPIC_API_KEY:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            message = client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1500,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
            return message.content[0].text.strip()
        except Exception as e:
            logger.warning(f"Anthropic chat failed: {e}")

    return "AI answer generation is unavailable — no API key configured. Please add your GROQ_API_KEY to the .env file."
