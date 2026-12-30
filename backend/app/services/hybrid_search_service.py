"""User-scoped lexical and semantic search for Study Hub files."""
import collections
import difflib
import html
import json
import logging
import math
import os
import re
import threading
from datetime import date, datetime
from typing import List, Optional, Set, Tuple

from sqlalchemy.orm import Session

from app.models.learning_resource import LearningResource
from app.services.rag_service import (
    _build_user_file_index,
    _cosine_similarity,
    _file_search_tokens,
    get_embedding,
)

logger = logging.getLogger(__name__)

_FILTER_RE = re.compile(
    r'\b(filetype|tag|after|before):("(?:[^"\\]|\\.)*"|[^\s]+)',
    re.IGNORECASE,
)
_PHRASE_RE = re.compile(r'"([^"]+)"')
_NOT_RE = re.compile(r'\bNOT\s+("[^"]+"|[^\s]+)', re.IGNORECASE)
_WORD_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)
_INDEX_CACHE = {}
_INDEX_CACHE_LOCK = threading.RLock()
_MAX_CACHED_SCOPES = 64


def _uuid_or_value(value: str):
    import uuid

    try:
        return uuid.UUID(str(value))
    except ValueError:
        return value


def _index_signature(db: Session, user_id: str, resource_id: Optional[str]) -> tuple:
    query = db.query(
        LearningResource.id,
        LearningResource.content_hash,
        LearningResource.file_modified_at,
        LearningResource.updated_at,
        LearningResource.processing_status,
        LearningResource.access_count,
    ).filter(
        LearningResource.user_id == _uuid_or_value(user_id),
        LearningResource.processing_status == "completed",
    )
    if resource_id:
        query = query.filter(LearningResource.id == _uuid_or_value(resource_id))

    return tuple(sorted(
        (
            str(row.id),
            row.content_hash,
            row.file_modified_at.isoformat() if row.file_modified_at else None,
            row.updated_at.isoformat() if row.updated_at else None,
            row.processing_status,
            row.access_count or 0,
        )
        for row in query.all()
    ))


def _cached_user_index(
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
) -> Tuple[dict, dict, dict, dict, float]:
    scope = (str(user_id), str(resource_id) if resource_id else None)
    signature = _index_signature(db, user_id, resource_id)
    with _INDEX_CACHE_LOCK:
        cached = _INDEX_CACHE.get(scope)
        if cached and cached[0] == signature:
            return cached[1]

    raw_index = _build_user_file_index(db, user_id, resource_id)
    prepared = _prepare_records(raw_index)
    with _INDEX_CACHE_LOCK:
        _INDEX_CACHE[scope] = (signature, (raw_index, *prepared))
        while len(_INDEX_CACHE) > _MAX_CACHED_SCOPES:
            _INDEX_CACHE.pop(next(iter(_INDEX_CACHE)))
    return raw_index, *prepared


def _strip_markup(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"</?[A-Za-z][^>]*>", " ", text)
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", text)
    return re.sub(r"[*_~`]", " ", text)


def _stem(token: str) -> str:
    if len(token) > 5 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 6 and token.endswith("ing"):
        root = token[:-3]
        return root[:-1] if len(root) > 2 and root[-1] == root[-2] else root
    if len(token) > 5 and token.endswith("ed"):
        return token[:-2]
    if len(token) > 5 and token.endswith("es"):
        return token[:-2]
    if len(token) > 4 and token.endswith("s"):
        return token[:-1]
    return token


def _search_tokens(text: str) -> List[str]:
    return [_stem(token) for token in _file_search_tokens(_strip_markup(text))]


def _parse_query(query: str) -> dict:
    filters = {"filetypes": [], "tags": [], "after": None, "before": None}

    def remove_filter(match: re.Match) -> str:
        key, value = match.group(1).lower(), match.group(2)
        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1].replace('\\"', '"')
        if key == "filetype":
            filters["filetypes"].append(value.lower().lstrip("."))
        elif key == "tag":
            filters["tags"].append(value.casefold())
        else:
            try:
                filters[key] = date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError(f"{key}: must use YYYY-MM-DD") from exc
        return " "

    clean_query = _FILTER_RE.sub(remove_filter, query)
    has_boolean = bool(re.search(r"\b(?:AND|OR|NOT)\b", clean_query, re.IGNORECASE))
    negative_raw = []

    def remove_negative(match: re.Match) -> str:
        negative_raw.append(match.group(1))
        return " "

    clean_query = _NOT_RE.sub(remove_negative, clean_query)
    phrases = []

    def preserve_phrase(match: re.Match) -> str:
        phrases.append(match.group(1))
        return f" __phrase{len(phrases) - 1}__ "

    clean_query = _PHRASE_RE.sub(preserve_phrase, clean_query)

    def make_clause(value: str) -> Optional[Tuple[str, object]]:
        phrase_match = re.fullmatch(r"__phrase(\d+)__", value, re.IGNORECASE)
        if phrase_match:
            phrase = phrases[int(phrase_match.group(1))]
            phrase_terms = _search_tokens(phrase)
            return ("phrase", (" ".join(phrase_terms), phrase_terms))
        terms = _search_tokens(value)
        return ("terms", terms) if terms else None

    groups = []
    for group_text in re.split(r"\bOR\b", clean_query, flags=re.IGNORECASE):
        clauses = [
            clause
            for value in re.split(r"\s+", group_text.strip())
            if value and value.upper() != "AND"
            for clause in [make_clause(value)]
            if clause is not None
        ]
        if clauses:
            groups.append(clauses)

    negative = []
    for value in negative_raw:
        phrase_match = re.fullmatch(r'"([^"]+)"', value)
        if phrase_match:
            phrase_terms = _search_tokens(phrase_match.group(1))
            negative.append(("phrase", (" ".join(phrase_terms), phrase_terms)))
        else:
            terms = _search_tokens(value.strip('"'))
            if terms:
                negative.append(("terms", terms))

    terms = list(dict.fromkeys(
        term
        for clause_group in groups
        for clause_type, clause_value in clause_group
        for term in (clause_value[1] if clause_type == "phrase" else clause_value)
    ))
    return {
        "groups": groups,
        "negative": negative,
        "terms": terms,
        "filters": filters,
        "has_boolean_or_phrase": bool(has_boolean or any(
            clause_type == "phrase"
            for group in groups
            for clause_type, _ in group
        )),
    }


def _prepare_records(file_index: dict) -> Tuple[dict, dict, dict, float]:
    records = {}
    document_frequency = collections.Counter()
    postings = collections.defaultdict(set)
    total_length = 0

    for resource_id, record in file_index.items():
        resource = record["resource"]
        content = record["raw_content"]
        content_terms = _search_tokens(content)
        title_terms = set(_search_tokens(record["title_text"]))
        path_terms = set(_search_tokens(record["path_text"]))
        tag_terms = set(_search_tokens(record["tags_text"]))
        term_frequency = collections.Counter(content_terms)
        all_terms = title_terms | path_terms | tag_terms | set(term_frequency)
        searchable_text = " ".join(
            _search_tokens(
                " ".join((
                    record["title_text"],
                    record["path_text"],
                    record["tags_text"],
                    content,
                ))
            )
        )
        modified_at = resource.file_modified_at
        if modified_at is None and resource.file_path and os.path.isfile(resource.file_path):
            try:
                modified_at = datetime.fromtimestamp(os.path.getmtime(resource.file_path))
            except OSError as exc:
                logger.warning("Could not read file modification time for resource %s: %s", resource_id, exc)

        record.update({
            "title_terms": title_terms,
            "path_terms": path_terms,
            "tag_terms": tag_terms,
            "content_terms": term_frequency,
            "all_terms": all_terms,
            "searchable_text": searchable_text,
            "modified_at": modified_at or resource.updated_at or resource.created_at,
        })
        records[resource_id] = record
        document_frequency.update(term_frequency.keys())
        for term in all_terms:
            postings[term].add(resource_id)
        total_length += len(content_terms)

    average_length = total_length / max(len(records), 1)
    return records, document_frequency, postings, average_length


def _lexical_candidates(query: dict, postings: dict, allowed_ids: Set[str]) -> Set[str]:
    if not query["groups"]:
        return set(allowed_ids)

    candidates = set()
    for group in query["groups"]:
        group_ids = set(allowed_ids)
        for clause_type, value in group:
            terms = value[1] if clause_type == "phrase" else value
            for term in terms:
                term_ids = set().union(*(
                    ids for indexed_term, ids in postings.items()
                    if _matches_term(term, {indexed_term})
                )) if postings else set()
                group_ids.intersection_update(term_ids)
        candidates.update(group_ids)
    return candidates


def _matches_term(term: str, terms: Set[str]) -> bool:
    return term in terms or any(
        len(term) >= 4 and candidate.startswith(term) and len(candidate) - len(term) <= 3
        for candidate in terms
    )


def _matches_clause(clause: Tuple[str, object], record: dict) -> bool:
    clause_type, value = clause
    if clause_type == "phrase":
        phrase, _ = value
        return bool(phrase) and phrase in record["searchable_text"]
    return all(_matches_term(term, record["all_terms"]) for term in value)


def _passes_query(query: dict, record: dict) -> bool:
    if query["groups"] and not any(
        all(_matches_clause(clause, record) for clause in group)
        for group in query["groups"]
    ):
        return False
    return not any(_matches_clause(clause, record) for clause in query["negative"])


def _passes_filters(filters: dict, record: dict) -> bool:
    resource = record["resource"]
    filetype = (resource.resource_type or "").lower().lstrip(".")
    if filters["filetypes"] and filetype not in filters["filetypes"]:
        return False
    if filters["tags"]:
        tag_values = {
            " ".join(_search_tokens(value.strip()))
            for value in (resource.subject, resource.topic)
            if value and value.strip()
        }
        tag_values.update(
            " ".join(_search_tokens(chunk.section.strip()))
            for chunk in record["chunks"]
            if chunk.section and chunk.section.strip()
        )
        requested_tags = {" ".join(_search_tokens(tag)) for tag in filters["tags"]}
        if not requested_tags.intersection(tag_values):
            return False
    modified = record["modified_at"]
    if modified and filters["after"] and modified.date() < filters["after"]:
        return False
    if modified and filters["before"] and modified.date() > filters["before"]:
        return False
    return True


def _bm25_score(
    terms: List[str],
    record: dict,
    document_frequency: dict,
    document_count: int,
    average_length: float,
) -> float:
    frequencies = record["content_terms"]
    length = sum(frequencies.values())
    score = 0.0
    for term in set(terms):
        count = sum(
            frequency for candidate, frequency in frequencies.items()
            if _matches_term(term, {candidate})
        )
        if not count:
            continue
        df = document_frequency.get(term, 0)
        if not df:
            df = sum(
                1 for value in document_frequency
                if _matches_term(term, {value})
            )
        inverse_frequency = math.log(
            1 + (document_count - df + 0.5) / (df + 0.5)
        )
        denominator = count + 1.5 * (1 - 0.75 + 0.75 * length / max(average_length, 1))
        score += inverse_frequency * count * 2.5 / max(denominator, 1e-9)
    return score


def _lexical_score(
    query: dict,
    record: dict,
    document_frequency: dict,
    document_count: int,
    average_length: float,
) -> float:
    score = _bm25_score(
        query["terms"], record, document_frequency, document_count, average_length
    )
    for term in query["terms"]:
        if _matches_term(term, record["title_terms"]):
            score += 10
        if _matches_term(term, record["tag_terms"]):
            score += 8
        if _matches_term(term, record["path_terms"]):
            score += 5
        content_count = sum(
            count for token, count in record["content_terms"].items()
            if _matches_term(term, {token})
        )
        if content_count:
            score += 2 + max(0, content_count - 1)
    return score or (1.0 if not query["terms"] else 0.0)


def _reciprocal_rank_fusion(
    lexical_order: List[str],
    semantic_order: List[str],
    rank_constant: int = 60,
) -> dict:
    fused = collections.defaultdict(float)
    for rank, resource_id in enumerate(lexical_order, start=1):
        fused[resource_id] += 0.65 / (rank_constant + rank)
    for rank, resource_id in enumerate(semantic_order, start=1):
        fused[resource_id] += 0.35 / (rank_constant + rank)
    return dict(fused)


def _fuzzy_query(query: dict, vocabulary: Set[str]) -> Tuple[dict, List[dict]]:
    replacements = {}
    for term in query["terms"]:
        if term not in vocabulary and len(term) >= 4:
            matches = difflib.get_close_matches(term, vocabulary, n=1, cutoff=0.78)
            if matches:
                replacements[term] = matches[0]
    if not replacements:
        return query, []

    corrected = {**query, "groups": []}
    for group in query["groups"]:
        new_group = []
        for clause_type, value in group:
            if clause_type == "phrase":
                new_group.append((clause_type, value))
            else:
                new_group.append((
                    clause_type,
                    [replacements.get(term, term) for term in value],
                ))
        corrected["groups"].append(new_group)
    corrected["terms"] = [replacements.get(term, term) for term in query["terms"]]
    return corrected, [
        {"from": original, "to": replacement}
        for original, replacement in replacements.items()
    ]


def _semantic_scores(records: dict, query_terms: List[str]) -> dict:
    if not query_terms:
        return {}
    query_embedding = get_embedding(" ".join(query_terms))
    if query_embedding is None:
        return {}

    scores = {}
    for resource_id, record in records.items():
        best_score = 0.0
        for chunk in record["chunks"]:
            if not chunk.embedding_json:
                continue
            try:
                chunk_embedding = json.loads(chunk.embedding_json)
            except (TypeError, ValueError) as exc:
                logger.warning("Invalid stored embedding for chunk %s: %s", chunk.id, exc)
                continue
            if len(chunk_embedding) != len(query_embedding):
                continue
            best_score = max(best_score, _cosine_similarity(query_embedding, chunk_embedding))
        if best_score > 0:
            scores[resource_id] = best_score
    return scores


def _make_snippet(content: str, terms: List[str], max_chars: int = 220) -> Tuple[str, List[dict]]:
    matches = []
    for match in _WORD_RE.finditer(content):
        token_terms = set(_search_tokens(match.group(0)))
        if token_terms.intersection(terms):
            matches.append(match)

    if not matches:
        snippet = content[:max_chars].strip()
        return snippet, []

    first = matches[0]
    start = max(0, first.start() - max_chars // 3)
    end = min(len(content), start + max_chars)
    if start:
        next_space = content.find(" ", start)
        if next_space != -1 and next_space < first.start():
            start = next_space + 1
    snippet = content[start:end].strip()
    leading_trim = len(content[start:end]) - len(content[start:end].lstrip())
    snippet_start = start + leading_trim
    highlights = [
        {"start": match.start() - snippet_start, "end": match.end() - snippet_start}
        for match in matches
        if snippet_start <= match.start() and match.end() <= start + len(snippet) + leading_trim
    ]
    return snippet, highlights


def _facet_counts(records: List[dict]) -> dict:
    filetypes = collections.Counter()
    tags = collections.Counter()
    for record in records:
        resource = record["resource"]
        filetypes[(resource.resource_type or "unknown").lower()] += 1
        for value in (resource.subject, resource.topic):
            if value and value.strip():
                tags[value.strip()] += 1
        for chunk in record["chunks"]:
            if chunk.section and chunk.section.strip():
                tags[chunk.section.strip()] += 1
    return {
        "filetypes": [{"value": value, "count": count} for value, count in filetypes.most_common()],
        "tags": [{"value": value, "count": count} for value, count in tags.most_common()],
    }


def search_user_files(
    query_text: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    limit: int = 20,
) -> dict:
    query = _parse_query(query_text)
    _, records, document_frequency, postings, average_length = _cached_user_index(
        db, user_id, resource_id
    )
    allowed = {
        key: record for key, record in records.items()
        if _passes_filters(query["filters"], record)
    }
    if not allowed:
        return {"files": [], "facets": {"filetypes": [], "tags": []}, "corrections": []}

    candidates = _lexical_candidates(query, postings, set(allowed))
    lexical_matches = {
        key: record for key, record in allowed.items()
        if key in candidates and _passes_query(query, record)
    }
    corrections = []
    if query["terms"] and not lexical_matches:
        vocabulary = set().union(*(record["all_terms"] for record in allowed.values()))
        corrected_query, corrections = _fuzzy_query(query, vocabulary)
        if corrections:
            corrected_candidates = _lexical_candidates(
                corrected_query, postings, set(allowed)
            )
            lexical_matches = {
                key: record for key, record in allowed.items()
                if key in corrected_candidates and _passes_query(corrected_query, record)
            }
            if lexical_matches:
                query = corrected_query
            else:
                corrections = []

    lexical_scores = {
        key: _lexical_score(
            query, record, document_frequency, len(records), average_length
        )
        for key, record in lexical_matches.items()
    }
    lexical_order = sorted(
        lexical_scores, key=lambda key: lexical_scores[key], reverse=True
    )

    semantic_candidates = allowed
    if query["has_boolean_or_phrase"]:
        semantic_candidates = lexical_matches
    semantic_scores = _semantic_scores(semantic_candidates, query["terms"])
    semantic_order = sorted(
        semantic_scores, key=lambda key: semantic_scores[key], reverse=True
    )

    fused_scores = _reciprocal_rank_fusion(lexical_order, semantic_order)
    candidate_ids = set(fused_scores)
    now = datetime.utcnow()
    fused = []
    for key in candidate_ids:
        record = records[key]
        resource = record["resource"]
        score = fused_scores[key]
        age_days = max((now - record["modified_at"]).days, 0) if record["modified_at"] else 3650
        score += 0.001 * math.exp(-age_days / 365)
        score += 0.0005 * math.log1p(resource.access_count or 0)
        fused.append((key, score))
    fused.sort(key=lambda item: item[1], reverse=True)

    all_results = [records[key] for key, _ in fused]
    files = []
    for key, score in fused[:limit]:
        record = records[key]
        snippet, highlights = _make_snippet(
            record["raw_content"], query["terms"]
        )
        resource = record["resource"]
        files.append({
            "id": str(resource.id),
            "title": resource.title,
            "resource_type": resource.resource_type,
            "file_size": resource.file_size,
            "modified_at": record["modified_at"].isoformat() if record["modified_at"] else None,
            "score": round(score, 6),
            "snippet": snippet,
            "highlights": highlights,
        })

    return {
        "files": files,
        "facets": _facet_counts(all_results),
        "corrections": corrections,
    }


def suggest_user_files(
    prefix: str,
    db: Session,
    user_id: str,
    resource_id: Optional[str] = None,
    limit: int = 8,
) -> List[str]:
    normalized_prefix = prefix.strip().casefold()
    if len(normalized_prefix) < 2:
        return []
    raw_index, _, _, _, _ = _cached_user_index(db, user_id, resource_id)
    vocabulary = set()
    for record in raw_index.values():
        for value in (
            record["title_text"],
            record["path_text"],
            record["tags_text"],
            record["raw_content"],
        ):
            vocabulary.update(_search_tokens(value))
    return sorted(
        (term for term in vocabulary if term.startswith(normalized_prefix)),
        key=lambda term: (len(term), term),
    )[:limit]
