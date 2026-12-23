"""
Resource recommendation service.
Suggests YouTube videos, courses, and books based on the student's topic.
"""
import json
import re
import logging
from typing import List, Dict, Optional

from app.core.config import settings
from app.services.rag_service import _call_llm

logger = logging.getLogger(__name__)


def _youtube_search(query: str, max_results: int = 5) -> List[Dict]:
    youtube_key = getattr(settings, "YOUTUBE_API_KEY", "")
    if not youtube_key:
        return []
    try:
        import urllib.request
        import urllib.parse

        params = urllib.parse.urlencode({
            "part": "snippet", "q": query, "type": "video",
            "maxResults": max_results, "relevanceLanguage": "en", "key": youtube_key,
        })
        url = f"https://www.googleapis.com/youtube/v3/search?{params}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read().decode())

        results = []
        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            video_id = item.get("id", {}).get("videoId", "")
            results.append({
                "type": "youtube",
                "title": snippet.get("title", ""),
                "description": snippet.get("description", "")[:200],
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
                "channel": snippet.get("channelTitle", ""),
                "platform": "YouTube",
            })
        return results
    except Exception as e:
        logger.warning(f"YouTube API error: {e}")
        return []


def _llm_recommendations(topic: str, subject: str = "", count: int = 8) -> List[Dict]:
    system = (
        "You are an expert academic advisor. Recommend high-quality, freely accessible learning resources. "
        "Return a JSON array. Each item must have: "
        '{"type": "youtube|course|book", "title": "...", "description": "...", "url": "...", "platform": "...", "why": "..."}. '
        "Use real, accurate URLs only (YouTube channels/playlists, Coursera, edX, Khan Academy, etc.)."
    )
    user = (
        f"Topic: {topic}\nSubject area: {subject or 'General'}\n\n"
        f"Recommend {count} high-quality learning resources (mix of YouTube, courses, books) "
        f"for a university student. Return a JSON array."
    )

    raw = _call_llm(system, user)
    raw = re.sub(r"```(?:json)?", "", raw).replace("```", "")
    start = raw.find("[")
    end = raw.rfind("]")
    if start != -1 and end != -1:
        try:
            data = json.loads(raw[start:end + 1])
            if isinstance(data, list):
                return data[:count]
        except json.JSONDecodeError:
            pass
    return []


def get_recommendations(
    topic: str,
    subject: str = "",
    resource_types: Optional[List[str]] = None,
    count: int = 8,
) -> List[Dict]:
    if resource_types is None:
        resource_types = ["youtube", "course", "book"]

    results = []

    if "youtube" in resource_types:
        query = f"{topic} {subject} tutorial lecture".strip()
        results.extend(_youtube_search(query, max_results=min(5, count)))

    remaining = count - len(results)
    if remaining > 0:
        for item in _llm_recommendations(topic, subject, count=remaining + 2):
            if not resource_types or item.get("type", "").lower() in resource_types:
                results.append(item)
            if len(results) >= count:
                break

    return results[:count]
