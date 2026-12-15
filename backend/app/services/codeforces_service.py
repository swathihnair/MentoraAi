"""
Codeforces API Service
Integrates with official Codeforces API: https://codeforces.com/apiHelp
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

CODEFORCES_API_BASE = "https://codeforces.com/api"


class CodeforcesAPIError(Exception):
    """Custom exception for Codeforces API errors"""
    pass


class CodeforcesService:
    """Service for Codeforces API integration"""
    
    @staticmethod
    async def get_user_info(handle: str) -> Dict:
        """
        Fetch user profile information from Codeforces
        
        Args:
            handle: Codeforces handle/username
            
        Returns:
            User profile data
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{CODEFORCES_API_BASE}/user.info"
                params = {"handles": handle}
                
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        raise CodeforcesAPIError(f"API returned status {response.status}")
                    
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        raise CodeforcesAPIError(data.get("comment", "Unknown error"))
                    
                    users = data.get("result", [])
                    if not users:
                        raise CodeforcesAPIError(f"User '{handle}' not found")
                    
                    return users[0]
        except asyncio.TimeoutError:
            raise CodeforcesAPIError("Request timeout")
        except Exception as e:
            logger.error(f"Error fetching Codeforces user info: {str(e)}")
            raise CodeforcesAPIError(str(e))
    
    
    @staticmethod
    async def get_user_submissions(handle: str, limit: int = 100) -> List[Dict]:
        """
        Fetch user's submission history
        
        Args:
            handle: Codeforces handle
            limit: Number of submissions to fetch
            
        Returns:
            List of submissions
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{CODEFORCES_API_BASE}/user.status"
                params = {
                    "handle": handle,
                    "count": limit
                }
                
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        raise CodeforcesAPIError(f"API returned status {response.status}")
                    
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        raise CodeforcesAPIError(data.get("comment", "Unknown error"))
                    
                    return data.get("result", [])
        except asyncio.TimeoutError:
            raise CodeforcesAPIError("Request timeout")
        except Exception as e:
            logger.error(f"Error fetching Codeforces submissions: {str(e)}")
            raise CodeforcesAPIError(str(e))
    
    
    @staticmethod
    async def get_problem_set() -> Dict:
        """
        Fetch all problems and their metadata
        
        Returns:
            Problem set with problems and statistics
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{CODEFORCES_API_BASE}/problemset.problems"
                
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    if response.status != 200:
                        raise CodeforcesAPIError(f"API returned status {response.status}")
                    
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        raise CodeforcesAPIError(data.get("comment", "Unknown error"))
                    
                    return data.get("result", {})
        except asyncio.TimeoutError:
            raise CodeforcesAPIError("Request timeout - problem set too large")
        except Exception as e:
            logger.error(f"Error fetching Codeforces problem set: {str(e)}")
            raise CodeforcesAPIError(str(e))
    
    
    @staticmethod
    async def get_contest_ratings(handle: str) -> List[Dict]:
        """
        Fetch user's contest participation and ratings
        
        Args:
            handle: Codeforces handle
            
        Returns:
            List of contest participations
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{CODEFORCES_API_BASE}/user.rating"
                params = {"handle": handle}
                
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        raise CodeforcesAPIError(f"API returned status {response.status}")
                    
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        raise CodeforcesAPIError(data.get("comment", "Unknown error"))
                    
                    return data.get("result", [])
        except asyncio.TimeoutError:
            raise CodeforcesAPIError("Request timeout")
        except Exception as e:
            logger.error(f"Error fetching Codeforces ratings: {str(e)}")
            raise CodeforcesAPIError(str(e))
    
    
    @staticmethod
    def parse_submission(submission: Dict) -> Dict:
        """
        Parse Codeforces submission into standard format
        
        Args:
            submission: Raw submission data from API
            
        Returns:
            Standardized submission data
        """
        problem = submission.get("problem", {})
        
        return {
            "submission_id": str(submission.get("id", "")),
            "problem_id": f"{problem.get('contestId', '')}/{problem.get('index', '')}",
            "problem_name": problem.get("name", ""),
            "problem_index": problem.get("index", ""),
            "contest_id": problem.get("contestId", ""),
            "tags": problem.get("tags", []),
            "difficulty": problem.get("rating", 0),
            "verdict": submission.get("verdict", ""),
            "programming_language": submission.get("programmingLanguage", ""),
            "created_time": datetime.fromtimestamp(submission.get("createdTime", 0)),
            "submission_time": datetime.fromtimestamp(submission.get("createdTime", 0))
        }
    
    
    @staticmethod
    def extract_topics_from_submission(submission: Dict) -> List[str]:
        """
        Extract topic/tag information from submission
        
        Args:
            submission: Submission data
            
        Returns:
            List of topics
        """
        problem = submission.get("problem", {})
        tags = problem.get("tags", [])
        
        return [tag.lower() for tag in tags]
    
    
    @staticmethod
    def calculate_proficiency(submissions: List[Dict]) -> Dict:
        """
        Calculate topic-wise proficiency from submissions
        
        Args:
            submissions: List of parsed submissions
            
        Returns:
            Topic proficiency data
        """
        topic_stats = {}
        
        for submission in submissions:
            tags = submission.get("tags", [])
            verdict = submission.get("verdict", "")
            difficulty = submission.get("difficulty", 0)
            
            for tag in tags:
                if tag not in topic_stats:
                    topic_stats[tag] = {
                        "solved": 0,
                        "attempted": 0,
                        "total_difficulty": 0,
                        "max_difficulty": 0,
                        "problems": []
                    }
                
                topic_stats[tag]["attempted"] += 1
                topic_stats[tag]["total_difficulty"] += difficulty
                topic_stats[tag]["max_difficulty"] = max(topic_stats[tag]["max_difficulty"], difficulty)
                
                if verdict == "OK":
                    topic_stats[tag]["solved"] += 1
                
                problem_name = submission.get("problem_name", "")
                if problem_name and problem_name not in [p["name"] for p in topic_stats[tag]["problems"]]:
                    topic_stats[tag]["problems"].append({
                        "name": problem_name,
                        "verdict": verdict,
                        "difficulty": difficulty
                    })
        
        # Calculate proficiency scores
        proficiency = {}
        for topic, stats in topic_stats.items():
            if stats["attempted"] > 0:
                success_rate = (stats["solved"] / stats["attempted"]) * 100
                difficulty_score = min(stats["max_difficulty"] / 3500 * 100, 100)  # Normalize to 100
                
                # Combined score
                score = (success_rate * 0.6) + (difficulty_score * 0.4)
                
                # Determine level
                if score >= 80:
                    level = "expert"
                elif score >= 60:
                    level = "advanced"
                elif score >= 40:
                    level = "intermediate"
                else:
                    level = "beginner"
                
                proficiency[topic] = {
                    "level": level,
                    "score": round(score, 2),
                    "solved": stats["solved"],
                    "attempted": stats["attempted"],
                    "success_rate": round(success_rate, 2),
                    "max_difficulty": stats["max_difficulty"]
                }
        
        return proficiency


# Wrapper functions for sync context
def get_user_info_sync(handle: str) -> Dict:
    """Synchronous wrapper for get_user_info"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(CodeforcesService.get_user_info(handle))
    finally:
        loop.close()


def get_user_submissions_sync(handle: str, limit: int = 100) -> List[Dict]:
    """Synchronous wrapper for get_user_submissions"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(CodeforcesService.get_user_submissions(handle, limit))
    finally:
        loop.close()


def get_contest_ratings_sync(handle: str) -> List[Dict]:
    """Synchronous wrapper for get_contest_ratings"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(CodeforcesService.get_contest_ratings(handle))
    finally:
        loop.close()
