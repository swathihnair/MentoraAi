"""
LeetCode Profile Integration Service

Fetches public LeetCode profile data and submission statistics.
Uses publicly available GraphQL API endpoints.
"""

import logging
import requests
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from sqlalchemy.orm import Session
from uuid import UUID

from app.models.coding import (
    LeetCodeProfile, LeetCodeStatistics, LeetCodeTopicStats,
    LeetCodeSubmission, LeetCodeAssessment, LeetCodeRoadmap
)
from app.models.user import User

logger = logging.getLogger(__name__)


class LeetCodeService:
    """Service for LeetCode profile integration"""
    
    LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"
    LEETCODE_API_URL = "https://leetcode.com/api"
    
    # Rate limiting
    REQUEST_TIMEOUT = 10
    MAX_RETRIES = 3
    RETRY_DELAY = 2
    
    # Topic categories for classification
    TOPICS = [
        "Array", "String", "Hash Table", "Dynamic Programming",
        "Math", "Sorting", "Greedy", "Depth-First Search",
        "Binary Search", "Database", "Breadth-First Search",
        "Tree", "Matrix", "Two Pointers", "Binary Tree",
        "Bit Manipulation", "Stack", "Heap (Priority Queue)",
        "Graph", "Design", "Simulation", "Backtracking",
        "Counting", "Sliding Window", "Union Find",
        "Linked List", "Ordered Set", "Monotonic Stack",
        "Enumeration", "Recursion", "Trie", "Divide and Conquer",
        "Binary Search Tree", "Bitmask", "Queue",
        "Memoization", "Segment Tree", "Geometry", "Topological Sort",
        "Binary Indexed Tree", "Game Theory", "Hash Function",
        "Combinatorics", "String Matching", "Rolling Hash"
    ]
    
    @staticmethod
    def _make_request(url: str, json_data: dict = None, retries: int = 3) -> Optional[Dict]:
        """Make HTTP request with retry logic"""
        for attempt in range(retries):
            try:
                headers = {
                    "Content-Type": "application/json",
                    "User-Agent": "Mozilla/5.0"
                }
                
                if json_data:
                    response = requests.post(
                        url,
                        json=json_data,
                        headers=headers,
                        timeout=LeetCodeService.REQUEST_TIMEOUT
                    )
                else:
                    response = requests.get(
                        url,
                        headers=headers,
                        timeout=LeetCodeService.REQUEST_TIMEOUT
                    )
                
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {str(e)}")
                if attempt < retries - 1:
                    time.sleep(LeetCodeService.RETRY_DELAY)
                else:
                    logger.error(f"All retry attempts failed for {url}")
                    return None
        
        return None
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """Validate LeetCode username format"""
        if not username or len(username) < 3 or len(username) > 20:
            return False
        
        # Basic validation - alphanumeric, underscore, hyphen
        import re
        return bool(re.match(r'^[a-zA-Z0-9_-]+$', username))
    
    @staticmethod
    def extract_username_from_url(url: str) -> Optional[str]:
        """Extract username from LeetCode profile URL"""
        import re
        
        # Match patterns like:
        # https://leetcode.com/username
        # https://leetcode.com/u/username/
        # https://leetcode.com/username/
        
        patterns = [
            r'leetcode\.com/u/([a-zA-Z0-9_-]+)',
            r'leetcode\.com/([a-zA-Z0-9_-]+)/?$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def fetch_user_profile(username: str) -> Optional[Dict]:
        """Fetch user profile data from LeetCode"""
        
        query = """
        query getUserProfile($username: String!) {
            matchedUser(username: $username) {
                username
                profile {
                    realName
                    userAvatar
                    ranking
                    reputation
                }
                submitStats {
                    acSubmissionNum {
                        difficulty
                        count
                    }
                    totalSubmissionNum {
                        difficulty
                        count
                    }
                }
            }
            allQuestionsCount {
                difficulty
                count
            }
        }
        """
        
        variables = {"username": username}
        
        data = {
            "query": query,
            "variables": variables
        }
        
        result = LeetCodeService._make_request(
            LeetCodeService.LEETCODE_GRAPHQL_URL,
            json_data=data
        )
        
        if not result or 'data' not in result:
            return None
        
        matched_user = result.get('data', {}).get('matchedUser')
        if not matched_user:
            return None
        
        return result['data']
    
    @staticmethod
    def fetch_contest_info(username: str) -> Optional[Dict]:
        """Fetch user contest information"""
        
        query = """
        query userContestRankingInfo($username: String!) {
            userContestRanking(username: $username) {
                attendedContestsCount
                rating
                globalRanking
                topPercentage
            }
        }
        """
        
        variables = {"username": username}
        
        data = {
            "query": query,
            "variables": variables
        }
        
        result = LeetCodeService._make_request(
            LeetCodeService.LEETCODE_GRAPHQL_URL,
            json_data=data
        )
        
        if not result or 'data' not in result:
            return None
        
        return result.get('data', {}).get('userContestRanking')
    
    @staticmethod
    def fetch_recent_submissions(username: str, limit: int = 20) -> Optional[List[Dict]]:
        """Fetch recent AC submissions"""
        
        query = """
        query recentAcSubmissions($username: String!, $limit: Int!) {
            recentAcSubmissionList(username: $username, limit: $limit) {
                id
                title
                titleSlug
                timestamp
                statusDisplay
                lang
                runtime
                memory
            }
        }
        """
        
        variables = {
            "username": username,
            "limit": limit
        }
        
        data = {
            "query": query,
            "variables": variables
        }
        
        result = LeetCodeService._make_request(
            LeetCodeService.LEETCODE_GRAPHQL_URL,
            json_data=data
        )
        
        if not result or 'data' not in result:
            return None
        
        return result.get('data', {}).get('recentAcSubmissionList', [])
    
    @staticmethod
    def fetch_problem_details(title_slug: str) -> Optional[Dict]:
        """Fetch problem details including topics"""
        
        query = """
        query getQuestionDetail($titleSlug: String!) {
            question(titleSlug: $titleSlug) {
                questionId
                title
                difficulty
                topicTags {
                    name
                    slug
                }
                stats
            }
        }
        """
        
        variables = {"titleSlug": title_slug}
        
        data = {
            "query": query,
            "variables": variables
        }
        
        result = LeetCodeService._make_request(
            LeetCodeService.LEETCODE_GRAPHQL_URL,
            json_data=data
        )
        
        if not result or 'data' not in result:
            return None
        
        return result.get('data', {}).get('question')
    
    @staticmethod
    def parse_submission_stats(submit_stats: Dict) -> Dict:
        """Parse submission statistics"""
        
        ac_submissions = submit_stats.get('acSubmissionNum', [])
        
        stats = {
            'total_solved': 0,
            'easy_solved': 0,
            'medium_solved': 0,
            'hard_solved': 0
        }
        
        for item in ac_submissions:
            difficulty = item.get('difficulty', '').lower()
            count = item.get('count', 0)
            
            if difficulty == 'all':
                stats['total_solved'] = count
            elif difficulty == 'easy':
                stats['easy_solved'] = count
            elif difficulty == 'medium':
                stats['medium_solved'] = count
            elif difficulty == 'hard':
                stats['hard_solved'] = count
        
        return stats
    
    @staticmethod
    def connect_profile(db: Session, user_id: UUID, username: str) -> Dict:
        """Connect user to their LeetCode profile"""
        
        # Validate username
        if not LeetCodeService.validate_username(username):
            return {
                "success": False,
                "error": "Invalid username format"
            }
        
        # Check if profile already exists
        existing = db.query(LeetCodeProfile).filter(
            LeetCodeProfile.user_id == user_id
        ).first()
        
        if existing:
            return {
                "success": False,
                "error": "Profile already connected. Please disconnect first."
            }
        
        # Fetch profile data to validate
        profile_data = LeetCodeService.fetch_user_profile(username)
        
        if not profile_data or not profile_data.get('matchedUser'):
            return {
                "success": False,
                "error": "Profile not found. Please check the username."
            }
        
        # Create profile
        matched_user = profile_data['matchedUser']
        profile_info = matched_user.get('profile', {})
        
        profile = LeetCodeProfile(
            user_id=user_id,
            leetcode_username=username,
            profile_url=f"https://leetcode.com/{username}",
            real_name=profile_info.get('realName'),
            avatar_url=profile_info.get('userAvatar'),
            ranking=profile_info.get('ranking'),
            reputation=profile_info.get('reputation'),
            is_connected=True,
            sync_status="success",
            last_synced_at=datetime.utcnow()
        )
        
        db.add(profile)
        db.commit()
        db.refresh(profile)
        
        # Sync statistics immediately
        LeetCodeService.sync_statistics(db, user_id)
        
        return {
            "success": True,
            "profile": profile
        }
    
    @staticmethod
    def sync_statistics(db: Session, user_id: UUID) -> Dict:
        """Sync all LeetCode statistics for a user"""
        
        profile = db.query(LeetCodeProfile).filter(
            LeetCodeProfile.user_id == user_id,
            LeetCodeProfile.is_connected == True
        ).first()
        
        if not profile:
            return {
                "success": False,
                "error": "No connected profile found"
            }
        
        username = profile.leetcode_username
        
        # Update sync status
        profile.sync_status = "syncing"
        db.commit()
        
        try:
            # Fetch profile data
            profile_data = LeetCodeService.fetch_user_profile(username)
            
            if not profile_data or not profile_data.get('matchedUser'):
                profile.sync_status = "failed"
                db.commit()
                return {
                    "success": False,
                    "error": "Failed to fetch profile data"
                }
            
            matched_user = profile_data['matchedUser']
            submit_stats = matched_user.get('submitStats', {})
            all_questions = profile_data.get('allQuestionsCount', [])
            
            # Parse statistics
            stats = LeetCodeService.parse_submission_stats(submit_stats)
            
            # Parse total questions
            total_questions = {}
            for item in all_questions:
                difficulty = item.get('difficulty', '').lower()
                count = item.get('count', 0)
                total_questions[f"{difficulty}_total"] = count
            
            # Fetch contest info
            contest_info = LeetCodeService.fetch_contest_info(username)
            
            # Update or create statistics
            statistics = db.query(LeetCodeStatistics).filter(
                LeetCodeStatistics.user_id == user_id
            ).first()
            
            if not statistics:
                statistics = LeetCodeStatistics(user_id=user_id)
            
            statistics.total_solved = stats['total_solved']
            statistics.easy_solved = stats['easy_solved']
            statistics.medium_solved = stats['medium_solved']
            statistics.hard_solved = stats['hard_solved']
            
            statistics.easy_total = total_questions.get('easy_total')
            statistics.medium_total = total_questions.get('medium_total')
            statistics.hard_total = total_questions.get('hard_total')
            
            if contest_info:
                statistics.contest_rating = contest_info.get('rating')
                statistics.contest_ranking = contest_info.get('globalRanking')
                statistics.contests_attended = contest_info.get('attendedContestsCount', 0)
            
            statistics.updated_at = datetime.utcnow()
            
            db.add(statistics)
            
            # Fetch recent submissions for topic analysis
            submissions = LeetCodeService.fetch_recent_submissions(username, limit=100)
            
            if submissions:
                LeetCodeService._sync_submissions(db, user_id, submissions)
            
            # Update profile sync status
            profile.sync_status = "success"
            profile.last_synced_at = datetime.utcnow()
            
            db.commit()
            
            return {
                "success": True,
                "statistics": statistics
            }
            
        except Exception as e:
            logger.error(f"Error syncing LeetCode statistics: {str(e)}")
            profile.sync_status = "failed"
            db.commit()
            
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def _sync_submissions(db: Session, user_id: UUID, submissions: List[Dict]):
        """Sync submission data and calculate topic statistics"""
        
        topic_counts = {}
        
        for sub in submissions:
            title_slug = sub.get('titleSlug')
            if not title_slug:
                continue
            
            # Check if submission already exists
            existing = db.query(LeetCodeSubmission).filter(
                LeetCodeSubmission.user_id == user_id,
                LeetCodeSubmission.problem_slug == title_slug
            ).first()
            
            if existing:
                continue
            
            # Fetch problem details to get topics
            problem = LeetCodeService.fetch_problem_details(title_slug)
            
            if not problem:
                continue
            
            topics = [tag['name'] for tag in problem.get('topicTags', [])]
            difficulty = problem.get('difficulty', 'Medium')
            
            # Create submission record
            submission = LeetCodeSubmission(
                user_id=user_id,
                problem_id=problem.get('questionId'),
                problem_title=sub.get('title'),
                problem_slug=title_slug,
                difficulty=difficulty,
                topics=topics,
                submission_status=sub.get('statusDisplay', 'Accepted'),
                language=sub.get('lang'),
                runtime_ms=int(sub.get('runtime', '0').replace(' ms', '')) if sub.get('runtime') else None,
                submitted_at=datetime.fromtimestamp(int(sub['timestamp'])) if sub.get('timestamp') else None
            )
            
            db.add(submission)
            
            # Count topics
            for topic in topics:
                if topic not in topic_counts:
                    topic_counts[topic] = {'easy': 0, 'medium': 0, 'hard': 0, 'total': 0}
                
                topic_counts[topic]['total'] += 1
                topic_counts[topic][difficulty.lower()] += 1
        
        # Update topic statistics
        for topic_name, counts in topic_counts.items():
            topic_stat = db.query(LeetCodeTopicStats).filter(
                LeetCodeTopicStats.user_id == user_id,
                LeetCodeTopicStats.topic_name == topic_name
            ).first()
            
            if not topic_stat:
                topic_stat = LeetCodeTopicStats(
                    user_id=user_id,
                    topic_name=topic_name
                )
            
            topic_stat.solved_count = counts['total']
            topic_stat.easy_count = counts['easy']
            topic_stat.medium_count = counts['medium']
            topic_stat.hard_count = counts['hard']
            topic_stat.difficulty_breakdown = counts
            topic_stat.updated_at = datetime.utcnow()
            
            db.add(topic_stat)
        
        db.commit()
    
    @staticmethod
    def disconnect_profile(db: Session, user_id: UUID) -> Dict:
        """Disconnect LeetCode profile"""
        
        profile = db.query(LeetCodeProfile).filter(
            LeetCodeProfile.user_id == user_id
        ).first()
        
        if not profile:
            return {
                "success": False,
                "error": "No connected profile found"
            }
        
        profile.is_connected = False
        db.commit()
        
        return {
            "success": True
        }
    
    @staticmethod
    def get_profile_summary(db: Session, user_id: UUID) -> Optional[Dict]:
        """Get complete profile summary"""
        
        profile = db.query(LeetCodeProfile).filter(
            LeetCodeProfile.user_id == user_id,
            LeetCodeProfile.is_connected == True
        ).first()
        
        if not profile:
            return None
        
        statistics = db.query(LeetCodeStatistics).filter(
            LeetCodeStatistics.user_id == user_id
        ).first()
        
        topics = db.query(LeetCodeTopicStats).filter(
            LeetCodeTopicStats.user_id == user_id
        ).order_by(LeetCodeTopicStats.solved_count.desc()).all()
        
        return {
            "profile": profile,
            "statistics": statistics,
            "topics": topics
        }
