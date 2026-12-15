"""
LeetCode Integration Service
Retrieves publicly accessible LeetCode profile data using GraphQL API
Only fetches public profile information - no authentication required
"""

import aiohttp
import asyncio
from typing import Dict, Optional
from datetime import datetime
import logging
import json

logger = logging.getLogger(__name__)

LEETCODE_GRAPHQL_API = "https://leetcode.com/graphql"


class LeetCodeAPIError(Exception):
    """Custom exception for LeetCode API errors"""
    pass


class LeetCodeService:
    """Service for LeetCode public API integration"""
    
    # GraphQL query to fetch user profile (PUBLIC DATA ONLY)
    USER_PROFILE_QUERY = """
    query getUserProfile($username: String!) {
        allQuestionsCount {
            difficulty
            count
        }
        matchedUser(username: $username) {
            username
            profile {
                realName
                userAvatar
                countryName
            }
            submissionCalendar
            submitStatsGlobal {
                acSubmissionNum {
                    difficulty
                    count
                    submissions
                }
            }
            problemsSolvedBeatsStats {
                difficulty
                percentage
            }
        }
    }
    """

    @staticmethod
    async def validate_username(username: str) -> bool:
        """
        Validate that a LeetCode username is valid and public
        
        Args:
            username: LeetCode username
            
        Returns:
            True if username is valid and public profile exists
        """
        try:
            profile = await LeetCodeService.get_user_profile(username)
            return profile is not None
        except Exception as e:
            logger.error(f"Username validation failed for {username}: {str(e)}")
            return False

    @staticmethod
    async def get_user_profile(username: str) -> Optional[Dict]:
        """
        Fetch public user profile information from LeetCode
        
        Args:
            username: LeetCode username
            
        Returns:
            User profile data dictionary or None if not found
            
        Raises:
            LeetCodeAPIError: If API request fails
        """
        if not username or not isinstance(username, str):
            raise LeetCodeAPIError("Invalid username format")
        
        # Sanitize and normalize username
        username = username.strip().lower()
        if len(username) < 2 or len(username) > 50:
            raise LeetCodeAPIError("Username must be between 2 and 50 characters")

        try:
            timeout = aiohttp.ClientTimeout(total=10)
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": f"https://leetcode.com/{username}/",
                "Content-Type": "application/json",
            }
            
            payload = {
                "query": LeetCodeService.USER_PROFILE_QUERY,
                "variables": {"username": username}
            }

            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(
                    LEETCODE_GRAPHQL_API,
                    json=payload,
                    headers=headers
                ) as response:
                    # LeetCode returns 200 even for non-existent users
                    if response.status != 200:
                        raise LeetCodeAPIError(f"API returned status {response.status}")
                    
                    data = await response.json()
                    
                    # Check for GraphQL errors
                    if "errors" in data:
                        error_msg = data["errors"][0]["message"] if data["errors"] else "Unknown error"
                        logger.warning(f"GraphQL error for {username}: {error_msg}")
                        raise LeetCodeAPIError(f"Profile not found or is private: {error_msg}")
                    
                    # Extract user data
                    result = data.get("data", {})
                    matched_user = result.get("matchedUser")
                    
                    if not matched_user:
                        raise LeetCodeAPIError("Profile not found or is private")
                    
                    # Parse profile data
                    profile = LeetCodeService._parse_profile(matched_user, result)
                    return profile

        except asyncio.TimeoutError:
            raise LeetCodeAPIError("Request timeout - LeetCode server not responding")
        except aiohttp.ClientError as e:
            raise LeetCodeAPIError(f"Network error: {str(e)}")
        except json.JSONDecodeError:
            raise LeetCodeAPIError("Invalid response from LeetCode")
        except Exception as e:
            logger.error(f"Unexpected error fetching profile for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch profile: {str(e)}")

    @staticmethod
    def _parse_profile(matched_user: Dict, all_data: Dict) -> Dict:
        """
        Parse LeetCode GraphQL response into standardized format
        
        Args:
            matched_user: User data from GraphQL response
            all_data: Full GraphQL response with question counts
            
        Returns:
            Standardized profile dictionary
        """
        try:
            username = matched_user.get("username", "")
            profile = matched_user.get("profile", {})
            submit_stats = matched_user.get("submitStatsGlobal", {})
            
            # Extract problem counts by difficulty
            ac_submission_num = submit_stats.get("acSubmissionNum", [])
            easy_solved = 0
            medium_solved = 0
            hard_solved = 0
            
            for item in ac_submission_num:
                difficulty = item.get("difficulty", "")
                count = item.get("count", 0)
                
                if difficulty == "Easy":
                    easy_solved = count
                elif difficulty == "Medium":
                    medium_solved = count
                elif difficulty == "Hard":
                    hard_solved = count
            
            total_solved = easy_solved + medium_solved + hard_solved
            
            # Calculate acceptance rate
            acceptance_rate = 0.0
            if total_solved > 0 and ac_submission_num:
                total_submissions = sum(item.get("submissions", 0) for item in ac_submission_num)
                if total_submissions > 0:
                    acceptance_rate = (total_solved / total_submissions) * 100
            
            return {
                "username": username,
                "real_name": profile.get("realName", ""),
                "avatar_url": profile.get("userAvatar", ""),
                "country": profile.get("countryName", ""),
                "total_solved": total_solved,
                "easy_solved": easy_solved,
                "medium_solved": medium_solved,
                "hard_solved": hard_solved,
                "acceptance_rate": round(acceptance_rate, 2),
                "ranking": None,  # Not available in public GraphQL
                "is_premium": False,  # Not available in public GraphQL
                "last_updated": datetime.utcnow().isoformat(),
            }
        
        except Exception as e:
            logger.error(f"Error parsing profile: {str(e)}")
            raise LeetCodeAPIError(f"Failed to parse profile data: {str(e)}")

    @staticmethod
    async def get_submission_calendar(username: str) -> Optional[Dict]:
        """
        Fetch submission calendar data (activity history)
        
        Note: Requires additional GraphQL query - implement if needed
        
        Args:
            username: LeetCode username
            
        Returns:
            Submission calendar data or None
        """
        # This is available but requires separate query
        # Implement as needed for activity tracking
        return None

    @staticmethod
    def get_topics_analysis(profile_data: Dict) -> Dict:
        """
        Generate topic analysis recommendations based on problem distribution
        
        Args:
            profile_data: Profile data from get_user_profile
            
        Returns:
            Analysis dictionary with recommendations
        """
        total = profile_data.get("total_solved", 0)
        easy = profile_data.get("easy_solved", 0)
        medium = profile_data.get("medium_solved", 0)
        hard = profile_data.get("hard_solved", 0)
        
        analysis = {
            "total_problems": total,
            "distribution": {
                "easy_percentage": round((easy / total * 100), 1) if total > 0 else 0,
                "medium_percentage": round((medium / total * 100), 1) if total > 0 else 0,
                "hard_percentage": round((hard / total * 100), 1) if total > 0 else 0,
            },
            "recommendations": [],
            "strength": "",
            "weakness": "",
        }
        
        # Add recommendations based on problem distribution
        if total < 50:
            analysis["recommendations"].append("Build strong fundamentals - solve more easy problems")
        elif medium < easy * 0.5:
            analysis["recommendations"].append("Time to challenge yourself - increase medium problems")
        elif hard < total * 0.1:
            analysis["recommendations"].append("Practice hard problems to improve interview readiness")
        
        # Determine strength and weakness
        easy_ratio = easy / total if total > 0 else 0
        hard_ratio = hard / total if total > 0 else 0
        
        if easy_ratio > 0.6:
            analysis["strength"] = "Strong at fundamentals"
        elif hard_ratio > 0.3:
            analysis["strength"] = "Advanced problem solver"
        else:
            analysis["strength"] = "Well-rounded coder"
        
        if easy_ratio > 0.7:
            analysis["weakness"] = "Need to solve harder problems"
        elif hard_ratio < 0.05:
            analysis["weakness"] = "Limited experience with complex problems"
        else:
            analysis["weakness"] = "Continue building skills"
        
        return analysis
