from collections import defaultdict
from datetime import datetime
from typing import Dict, List


TOPIC_ALIASES = {
    "array": "Arrays",
    "string": "Strings",
    "hash-table": "Hashing",
    "two-pointers": "Two Pointers",
    "sliding-window": "Sliding Window",
    "binary-search": "Binary Search",
    "linked-list": "Linked Lists",
    "stack": "Stack",
    "queue": "Queue",
    "tree": "Trees",
    "binary-tree": "Binary Trees",
    "binary-search-tree": "Binary Search Trees",
    "graph": "Graphs",
    "breadth-first-search": "BFS",
    "depth-first-search": "DFS",
    "greedy": "Greedy Algorithms",
    "backtracking": "Backtracking",
    "dynamic-programming": "Dynamic Programming",
    "bit-manipulation": "Bit Manipulation",
    "heap-priority-queue": "Heap / Priority Queue",
    "sorting": "Sorting",
    "prefix-sum": "Prefix Sum",
    "recursion": "Recursion",
    "trie": "Tries",
    "union-find": "Union Find",
}


class LeetCodeAnalyticsService:
    @staticmethod
    def classify_topic(solved_count: int, difficulty: Dict[str, int], recent_count: int = 0) -> tuple:
        if solved_count == 0:
            return "not_assessed", "No verified solved problem is available for this topic."
        medium = difficulty.get("Medium", 0)
        hard = difficulty.get("Hard", 0)
        if solved_count >= 5 and (hard >= 1 or medium >= 3):
            return "strong", f"{solved_count} verified solved problems include {medium} Medium and {hard} Hard problems."
        if solved_count >= 2:
            return "moderate", f"{solved_count} verified solved problems show demonstrated practice, with room to improve consistency."
        return "weak", f"Only {solved_count} verified solved problem is available for this topic."

    @staticmethod
    def analyze(profile: Dict, catalog: List[Dict]) -> Dict:
        recent = profile.get("recent_submissions") or []
        catalog_by_slug = {item.get("titleSlug"): item for item in catalog if item.get("titleSlug")}
        topic_stats = defaultdict(lambda: {
            "solved_count": 0,
            "easy": 0,
            "medium": 0,
            "hard": 0,
            "problem_slugs": set(),
            "last_activity": None,
        })
        submissions = []

        for submission in recent:
            slug = submission.get("titleSlug")
            problem = catalog_by_slug.get(slug)
            if not problem:
                continue
            difficulty = problem.get("difficulty", "")
            timestamp = submission.get("timestamp")
            submitted_at = None
            if timestamp:
                try:
                    submitted_at = datetime.utcfromtimestamp(int(timestamp))
                except (TypeError, ValueError, OverflowError):
                    submitted_at = None
            submissions.append({
                "problem_id": problem.get("questionFrontendId"),
                "problem_title": problem.get("title"),
                "problem_slug": slug,
                "difficulty": difficulty,
                "topics": [tag.get("name") for tag in problem.get("topicTags") or []],
                "submission_status": "Accepted",
                "submitted_at": submitted_at,
            })
            for tag in problem.get("topicTags") or []:
                canonical = TOPIC_ALIASES.get(tag.get("slug"))
                if not canonical:
                    continue
                stat = topic_stats[canonical]
                if slug not in stat["problem_slugs"]:
                    stat["problem_slugs"].add(slug)
                    stat["solved_count"] += 1
                    stat[difficulty.lower()] += 1
                if submitted_at and (
                    not stat["last_activity"] or submitted_at > stat["last_activity"]
                ):
                    stat["last_activity"] = submitted_at

        topic_results = []
        for topic, stat in sorted(topic_stats.items()):
            difficulty = {"Easy": stat["easy"], "Medium": stat["medium"], "Hard": stat["hard"]}
            status, reason = LeetCodeAnalyticsService.classify_topic(
                stat["solved_count"], difficulty
            )
            topic_results.append({
                "topic_name": topic,
                "solved_count": stat["solved_count"],
                "difficulty_breakdown": difficulty,
                "assessment_status": status,
                "assessment_reason": reason,
                "last_activity": stat["last_activity"].isoformat() if stat["last_activity"] else None,
            })

        total = profile.get("total_solved") or 0
        easy = profile.get("easy_solved") or 0
        medium = profile.get("medium_solved") or 0
        hard = profile.get("hard_solved") or 0
        distribution = {
            "easy_percentage": round(easy / total * 100, 1) if total else 0,
            "medium_percentage": round(medium / total * 100, 1) if total else 0,
            "hard_percentage": round(hard / total * 100, 1) if total else 0,
        }
        strong = [item["topic_name"] for item in topic_results if item["assessment_status"] == "strong"]
        weak = [item["topic_name"] for item in topic_results if item["assessment_status"] == "weak"]
        moderate = [item["topic_name"] for item in topic_results if item["assessment_status"] == "moderate"]

        calendar = profile.get("submission_calendar") or {}
        active_days = sum(1 for count in calendar.values() if int(count or 0) > 0)
        recent_month = sum(int(count or 0) for count in calendar.values())
        consistency = min(100, round(active_days / 365 * 100, 1)) if calendar else None

        return {
            "topics": topic_results,
            "submissions": submissions,
            "distribution": distribution,
            "strong_topics": strong,
            "moderate_topics": moderate,
            "weak_topics": weak,
            "consistency": {
                "active_days": active_days,
                "submission_count": recent_month,
                "score": consistency,
            },
        }
