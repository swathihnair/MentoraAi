"""
RAG service: embeddings, retrieval, grounded answer generation, and web search.
"""
import json
import logging
import math
import re
import hashlib
import urllib.request
import urllib.parse
import collections
import html
from html.parser import HTMLParser
from typing import Iterable, List, Optional, Set, Tuple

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
# TF-IDF keyword vector (zero-dependency fallback)
# ---------------------------------------------------------------------------

_STOPWORDS = {
    "a","an","the","is","it","in","on","at","to","for","of","and","or","but",
    "not","with","this","that","are","was","were","be","been","being","have",
    "has","had","do","does","did","will","would","could","should","may","might",
    "i","you","we","they","he","she","what","which","who","how","when","where",
    "why","all","any","from","by","as","if","then","than","so","about","into",
    "also","just","can","its","their","there","here","our","your","his","her",
}

def _tokenize(text: str) -> List[str]:
    tokens = re.findall(r'[a-z0-9]+', text.lower())
    return [t for t in tokens if t not in _STOPWORDS and len(t) > 1]

def _tfidf_vector(text: str, vocab: List[str]) -> List[float]:
    tokens = _tokenize(text)
    total = len(tokens) if tokens else 1
    freq = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    vec = [freq.get(w, 0) / total for w in vocab]
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]

def _keyword_similarity(query: str, text: str) -> float:
    """Simple F1 keyword overlap — used only when BM25 corpus is unavailable."""
    query_tokens = set(_tokenize(query))
    text_tokens = set(_tokenize(text))
    if not query_tokens:
        return 0.0
    overlap = query_tokens & text_tokens
    precision = len(overlap) / len(query_tokens)
    recall = len(overlap) / max(len(text_tokens), 1)
    if precision + recall == 0:
        return 0.0
    return round((2 * precision * recall) / (precision + recall), 4) if overlap else 0.0


# ---------------------------------------------------------------------------
# BM25 scorer — much better than F1 for multi-word queries
# ---------------------------------------------------------------------------

class _BM25:
    """Pure-Python BM25Okapi. No dependencies."""

    def __init__(self, corpus: List[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        tokenized = [_tokenize(doc) for doc in corpus]
        self.n = len(tokenized)
        self.avgdl = sum(len(d) for d in tokenized) / max(self.n, 1)

        # document frequency
        df: dict = collections.defaultdict(int)
        for doc in tokenized:
            for term in set(doc):
                df[term] += 1
        self.df = df

        # term frequency per document
        self.tf: List[dict] = []
        self.dl: List[int] = []
        for doc in tokenized:
            freq: dict = collections.defaultdict(int)
            for term in doc:
                freq[term] += 1
            self.tf.append(freq)
            self.dl.append(len(doc))

    def score(self, query: str, doc_idx: int) -> float:
        query_terms = _tokenize(query)
        s = 0.0
        dl = self.dl[doc_idx]
        tf_doc = self.tf[doc_idx]
        for term in query_terms:
            if term not in tf_doc:
                continue
            idf = math.log((self.n - self.df.get(term, 0) + 0.5) /
                           (self.df.get(term, 0) + 0.5) + 1)
            tf = tf_doc[term]
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * dl / max(self.avgdl, 1))
            s += idf * numerator / max(denominator, 1e-9)
        return s


# ---------------------------------------------------------------------------
# Embeddings (OpenAI → sentence-transformers → keyword fallback)
# ---------------------------------------------------------------------------

def get_embedding(text: str) -> Optional[List[float]]:
    text = text.strip().replace("\n", " ")

    # 1. OpenAI
    if settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(input=text, model=settings.EMBEDDING_MODEL)
            return response.data[0].embedding
        except Exception as e:
            logger.warning(f"OpenAI embedding failed: {e}")

    # 2. Groq does not have an embeddings endpoint — skip

    # 3. sentence-transformers (local)
    try:
        from sentence_transformers import SentenceTransformer
        _model = getattr(get_embedding, "_st_model", None)
        if _model is None:
            _model = SentenceTransformer("all-MiniLM-L6-v2")
            get_embedding._st_model = _model
        return _model.encode(text, normalize_embeddings=True).tolist()
    except ImportError:
        logger.warning("sentence-transformers not installed — using keyword fallback for embeddings")
    except Exception as e:
        logger.warning(f"sentence-transformers failed: {e}")

    # 4. No embedding available — return None (keyword search used instead)
    return None


def embed_chunks(chunks: List[DocumentChunk], context: Optional[str] = None) -> None:
    """Embed chunks. If no embedder available, store a marker so keyword search still works."""
    for chunk in chunks:
        embedding_text = f"{context}\n\n{chunk.content}" if context else chunk.content
        vec = get_embedding(embedding_text)
        if vec:
            chunk.embedding_json = json.dumps(vec)
        else:
            # Store a simple hash fingerprint so we know the chunk was "processed"
            # Keyword search will handle retrieval
            chunk.embedding_json = None  # explicit None — keyword fallback kicks in


# ---------------------------------------------------------------------------
# Study Hub retrieval — user-scoped in-memory weighted file index
# ---------------------------------------------------------------------------

def _score_file_record(query_terms: List[str], record: dict) -> int:
    """Score one indexed file, requiring every query term to match."""
    score = 0
    for term in query_terms:
        name_match = bool(_matching_tokens(term, record["name"]))
        tag_match = bool(_matching_tokens(term, record["tags"]))
        path_match = bool(_matching_tokens(term, record["path"]))
        content_terms = _matching_tokens(term, record["content"])
        content_count = sum(record["content"][content_term] for content_term in content_terms)
        if not (name_match or tag_match or path_match or content_count):
            return 0

        score += 10 if name_match else 0
        score += 8 if tag_match else 0
        score += 5 if path_match else 0
        if content_count:
            score += 2 + max(0, content_count - 1)
    return score


def _matching_tokens(term: str, indexed_terms: Iterable[str]) -> Set[str]:
    return {
        indexed_term
        for indexed_term in indexed_terms
        if indexed_term == term
        or (
            len(term) >= 4
            and indexed_term.startswith(term)
            and len(indexed_term) - len(term) <= 3
        )
    }


def _file_search_tokens(text: str) -> List[str]:
    tokens = []
    for token in _tokenize(text):
        match = re.fullmatch(r"([a-z]+)(\d+)|(\d+)([a-z]+)", token)
        if not match:
            tokens.append(token)
            continue

        alpha_part = match.group(1) or match.group(4)
        number_part = match.group(2) or match.group(3)
        if len(alpha_part) > 1 and len(number_part) > 1:
            tokens.extend((alpha_part, number_part))
        else:
            tokens.append(token)
    return tokens


def _build_user_file_index(
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
) -> dict:
    import uuid as _uuid

    try:
        uid = _uuid.UUID(str(user_id))
    except Exception:
        uid = user_id

    resource_query = db.query(LearningResource).filter(
        LearningResource.user_id == uid,
        LearningResource.processing_status == "completed",
    )

    if resource_id:
        try:
            rid = _uuid.UUID(str(resource_id))
        except Exception:
            rid = resource_id
        resource_query = resource_query.filter(LearningResource.id == rid)

    resources = resource_query.all()
    if not resources:
        return {}

    resource_ids = [resource.id for resource in resources]
    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.resource_id.in_(resource_ids)
    ).order_by(DocumentChunk.chunk_index).all()
    chunks_by_resource: dict = collections.defaultdict(list)
    for chunk in chunks:
        chunks_by_resource[chunk.resource_id].append(chunk)

    file_index = {}
    for resource in resources:
        resource_chunks = chunks_by_resource[resource.id]
        tags = " ".join(
            value for value in (
                resource.subject,
                resource.topic,
                *(chunk.section for chunk in resource_chunks),
            )
            if value
        )
        content = resource.content or "\n".join(
            chunk.content for chunk in resource_chunks if chunk.content
        )
        file_index[str(resource.id)] = {
            "resource": resource,
            "chunks": resource_chunks,
            "title_text": resource.title or "",
            "path_text": resource.file_path or "",
            "tags_text": tags,
            "raw_content": content,
            "name": set(_file_search_tokens(resource.title or "")),
            "path": set(_file_search_tokens(resource.file_path or "")),
            "tags": set(_file_search_tokens(tags)),
            "content": collections.Counter(_file_search_tokens(content)),
        }
    return file_index


def search_user_files(
    query: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
) -> List[Tuple[LearningResource, float]]:
    query_terms = list(dict.fromkeys(_file_search_tokens(query)))
    if not query_terms:
        return []

    file_index = _build_user_file_index(db, user_id, resource_id)
    scored = []
    for record in file_index.values():
        file_score = _score_file_record(query_terms, record)
        if file_score:
            scored.append((record["resource"], file_score))

    if not scored:
        return []

    max_score = max(file_score for _, file_score in scored)
    scored.sort(key=lambda item: item[1], reverse=True)
    return [
        (resource, round(file_score / max_score, 4))
        for resource, file_score in scored
    ]


def retrieve_relevant_file_chunks(
    query: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    top_k: int = 5,
) -> List[Tuple[DocumentChunk, float]]:
    query_terms = list(dict.fromkeys(_file_search_tokens(query)))
    if not query_terms:
        return []

    file_index = _build_user_file_index(db, user_id, resource_id)
    scored = []
    for record in file_index.values():
        file_score = _score_file_record(query_terms, record)
        if file_score == 0:
            continue

        for chunk in record["chunks"]:
            chunk_terms = collections.Counter(_file_search_tokens(chunk.content))
            chunk_score = sum(
                chunk_terms[matching_term]
                for term in query_terms
                for matching_term in _matching_tokens(term, chunk_terms)
            )
            scored.append((chunk, file_score, chunk_score))

    if not scored:
        return []

    max_score = max(file_score for _, file_score, _ in scored)
    scored.sort(
        key=lambda item: (item[1], item[2], -item[0].chunk_index),
        reverse=True,
    )
    return [
        (chunk, round(file_score / max_score, 4))
        for chunk, file_score, _ in scored[:top_k]
    ]


def retrieve_relevant_chunks(
    query: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    top_k: int = 5,
) -> List[Tuple[DocumentChunk, float]]:
    import uuid as _uuid

    try:
        uid = _uuid.UUID(str(user_id))
    except Exception:
        uid = user_id

    q = db.query(DocumentChunk).join(LearningResource).filter(
        LearningResource.user_id == uid,
        LearningResource.processing_status == "completed",
    )
    if resource_id:
        try:
            rid = _uuid.UUID(str(resource_id))
        except Exception:
            rid = resource_id
        q = q.filter(LearningResource.id == rid)

    all_chunks = q.all()
    if not all_chunks:
        return []

    query_vec = get_embedding(query)
    embedded_chunks = []
    keyword_chunks = []
    for chunk in all_chunks:
        if query_vec is not None and chunk.embedding_json:
            embedded_chunks.append(chunk)
        else:
            keyword_chunks.append(chunk)

    scored = []
    for chunk in embedded_chunks:
        try:
            chunk_vec = json.loads(chunk.embedding_json)
            scored.append((chunk, _cosine_similarity(query_vec, chunk_vec)))
        except Exception:
            keyword_chunks.append(chunk)

    if keyword_chunks:
        bm25 = _BM25([chunk.content for chunk in keyword_chunks])
        raw_scores = [bm25.score(query, i) for i in range(len(keyword_chunks))]
        max_score = max(raw_scores) if raw_scores else 1.0
        for chunk, raw_score in zip(keyword_chunks, raw_scores):
            scored.append((chunk, round(raw_score / max(max_score, 1e-9), 4)))

    scored.sort(key=lambda item: item[1], reverse=True)
    return [(chunk, score) for chunk, score in scored if score > 0][:top_k]


# ---------------------------------------------------------------------------
# Web search
# ---------------------------------------------------------------------------

class _DuckDuckGoResultParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results: List[dict] = []
        self._active_result: Optional[dict] = None
        self._active_field: Optional[str] = None

    def handle_starttag(self, tag: str, attrs):
        attributes = dict(attrs)
        classes = set(attributes.get("class", "").split())
        if tag == "a" and "result__a" in classes:
            href = attributes.get("href", "")
            parsed_url = urllib.parse.urlparse(href)
            redirected_url = urllib.parse.parse_qs(parsed_url.query).get("uddg", [""])[0]
            url = redirected_url or (f"https:{href}" if href.startswith("//") else href)
            if urllib.parse.urlparse(url).scheme in {"http", "https"}:
                self._active_result = {
                    "title": "",
                    "snippet": "",
                    "url": url,
                    "source": "DuckDuckGo",
                    "type": "web",
                }
                self.results.append(self._active_result)
                self._active_field = "title"
        elif tag == "a" and "result__snippet" in classes and self._active_result:
            self._active_field = "snippet"

    def handle_endtag(self, tag: str):
        if tag == "a":
            self._active_field = None

    def handle_data(self, data: str):
        if self._active_result is not None and self._active_field:
            self._active_result[self._active_field] += data


def _parse_duckduckgo_results(html: str, num_results: int) -> List[dict]:
    parser = _DuckDuckGoResultParser()
    parser.feed(html)
    return [
        {**result, "title": result["title"].strip(), "snippet": result["snippet"].strip()}
        for result in parser.results
        if result["title"].strip()
    ][:num_results]


def _parse_wikipedia_results(data: dict, num_results: int) -> List[dict]:
    results = []
    for item in data.get("query", {}).get("search", []):
        title = item.get("title", "").strip()
        if not title:
            continue
        snippet = html.unescape(re.sub(r"<[^>]+>", "", item.get("snippet", ""))).strip()
        results.append({
            "title": title,
            "snippet": snippet,
            "url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
            "source": "Wikipedia",
            "type": "web",
        })
        if len(results) >= num_results:
            break
    return results


def web_search(query: str, num_results: int = 5) -> List[dict]:
    """
    Search for actual web results with DuckDuckGo, without requiring an API key.
    """
    try:
        params = urllib.parse.urlencode({"q": query})
        url = f"https://html.duckduckgo.com/html/?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "MentoraAI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        results = _parse_duckduckgo_results(html, num_results)
        if results:
            return results
    except Exception as e:
        logger.warning(f"DuckDuckGo web results unavailable: {e}")

    try:
        params = urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": num_results,
        })
        url = f"https://en.wikipedia.org/w/api.php?{params}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "MentoraAI/1.0 (academic study search)"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = _parse_wikipedia_results(data, num_results)
        if results:
            return results
    except Exception as e:
        logger.warning(f"Wikipedia search unavailable: {e}")

    # Keep Instant Answer results as a fallback when HTML search has no matches.
    try:
        params = urllib.parse.urlencode({"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"})
        url = f"https://api.duckduckgo.com/?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "MentoraAI/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())

        results = []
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
    chunks = retrieve_relevant_file_chunks(question, db, user_id, resource_id)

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
            + (
                "You may also reference the web snippets to supplement. "
                if web_results
                else "Do not use outside sources. "
            )
            + "Be clear, accurate, and educational. Structure your answer well."
        )
        answer_instructions = "Provide a thorough answer."
        if web_results:
            answer_instructions += " Cite document passages and web sources where relevant."
        else:
            answer_instructions += " Ground your answer only in the passages and cite document sources where relevant."
        user_prompt = (
            f"Study material passages:\n{doc_context}"
            f"{web_context}\n\n"
            f"Student's question: {question}\n\n"
            f"{answer_instructions}"
        )
        answer = _call_llm(system, user_prompt)

        if "no API key configured" in answer:
            answer = _format_retrieved_passages(chunks)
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
        if "no API key configured" in answer:
            answer = _format_web_passages(web_results)
        context_used = True

    else:
        answer = (
            "I couldn't find relevant content in your uploaded materials. "
            "Try uploading study materials or rephrasing your question."
        )
        context_used = False

    return {
        "answer": answer,
        "sources": doc_sources,
        "web_results": web_results,
        "context_used": context_used,
    }


def _format_retrieved_passages(chunks: List[Tuple[DocumentChunk, float]]) -> str:
    excerpt_lines = []
    for chunk, score in chunks:
        label = chunk.resource.title if chunk.resource else "Document"
        excerpt_lines.append(
            f"📄 **{label}** (relevance: {score:.0%})\n{chunk.content[:600]}"
        )
    return (
        "I found relevant passages in your uploaded materials. "
        "AI-generated answers are unavailable because no LLM provider is configured. "
        "Add GROQ_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY to backend/.env "
        "to enable generated answers.\n\n"
        "**Relevant passages:**\n\n"
        + "\n\n---\n\n".join(excerpt_lines)
    )


def _format_web_passages(results: List[dict]) -> str:
    excerpts = [
        f"**{item.get('title', 'Web result')}**\n{item.get('snippet', '')}"
        for item in results
        if item.get("snippet")
    ]
    return (
        "AI-generated answers are unavailable because no LLM provider is configured. "
        "Here are the web search results:\n\n"
        + ("\n\n".join(excerpts) if excerpts else "No useful web snippets were returned.")
    )


# ---------------------------------------------------------------------------
# LLM caller (Groq → OpenAI → Anthropic → fallback)
# ---------------------------------------------------------------------------

def _call_llm(system: str, user: str, temperature: float = 0.3, max_tokens: int = 1500) -> str:
    if settings.GROQ_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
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
                temperature=temperature,
                max_tokens=max_tokens,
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
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
            return message.content[0].text.strip()
        except Exception as e:
            logger.warning(f"Anthropic chat failed: {e}")

    return "AI answer generation is unavailable — no API key configured. Please add your GROQ_API_KEY to the .env file."
