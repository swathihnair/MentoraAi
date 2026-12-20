"""
LeetCode Personalized Roadmap Generator

Generates week-by-week coding preparation roadmaps based on skill assessment.
"""

import logging
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from uuid import UUID
import json

from app.models.coding import LeetCodeAssessment, LeetCodeRoadmap, LeetCodeTopicStats

logger = logging.getLogger(__name__)


class LeetCodeRoadmapGenerator:
    """Generates personalized coding roadmaps"""
    
    # Curated problem recommendations by topic
    PROBLEM_BANK = {
        "Array": [
            {"id": "1", "title": "Two Sum", "difficulty": "Easy", "url": "https://leetcode.com/problems/two-sum/"},
            {"id": "26", "title": "Remove Duplicates from Sorted Array", "difficulty": "Easy", "url": "https://leetcode.com/problems/remove-duplicates-from-sorted-array/"},
            {"id": "121", "title": "Best Time to Buy and Sell Stock", "difficulty": "Easy", "url": "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/"},
            {"id": "15", "title": "3Sum", "difficulty": "Medium", "url": "https://leetcode.com/problems/3sum/"},
            {"id": "53", "title": "Maximum Subarray", "difficulty": "Medium", "url": "https://leetcode.com/problems/maximum-subarray/"},
        ],
        "String": [
            {"id": "125", "title": "Valid Palindrome", "difficulty": "Easy", "url": "https://leetcode.com/problems/valid-palindrome/"},
            {"id": "3", "title": "Longest Substring Without Repeating Characters", "difficulty": "Medium", "url": "https://leetcode.com/problems/longest-substring-without-repeating-characters/"},
            {"id": "5", "title": "Longest Palindromic Substring", "difficulty": "Medium", "url": "https://leetcode.com/problems/longest-palindromic-substring/"},
        ],
        "Hash Table": [
            {"id": "217", "title": "Contains Duplicate", "difficulty": "Easy", "url": "https://leetcode.com/problems/contains-duplicate/"},
            {"id": "49", "title": "Group Anagrams", "difficulty": "Medium", "url": "https://leetcode.com/problems/group-anagrams/"},
            {"id": "128", "title": "Longest Consecutive Sequence", "difficulty": "Medium", "url": "https://leetcode.com/problems/longest-consecutive-sequence/"},
        ],
        "Two Pointers": [
            {"id": "167", "title": "Two Sum II", "difficulty": "Medium", "url": "https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/"},
            {"id": "11", "title": "Container With Most Water", "difficulty": "Medium", "url": "https://leetcode.com/problems/container-with-most-water/"},
        ],
        "Sliding Window": [
            {"id": "209", "title": "Minimum Size Subarray Sum", "difficulty": "Medium", "url": "https://leetcode.com/problems/minimum-size-subarray-sum/"},
            {"id": "424", "title": "Longest Repeating Character Replacement", "difficulty": "Medium", "url": "https://leetcode.com/problems/longest-repeating-character-replacement/"},
        ],
        "Binary Search": [
            {"id": "704", "title": "Binary Search", "difficulty": "Easy", "url": "https://leetcode.com/problems/binary-search/"},
            {"id": "33", "title": "Search in Rotated Sorted Array", "difficulty": "Medium", "url": "https://leetcode.com/problems/search-in-rotated-sorted-array/"},
            {"id": "153", "title": "Find Minimum in Rotated Sorted Array", "difficulty": "Medium", "url": "https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/"},
        ],
        "Linked List": [
            {"id": "206", "title": "Reverse Linked List", "difficulty": "Easy", "url": "https://leetcode.com/problems/reverse-linked-list/"},
            {"id": "21", "title": "Merge Two Sorted Lists", "difficulty": "Easy", "url": "https://leetcode.com/problems/merge-two-sorted-lists/"},
            {"id": "141", "title": "Linked List Cycle", "difficulty": "Easy", "url": "https://leetcode.com/problems/linked-list-cycle/"},
            {"id": "19", "title": "Remove Nth Node From End of List", "difficulty": "Medium", "url": "https://leetcode.com/problems/remove-nth-node-from-end-of-list/"},
        ],
        "Stack": [
            {"id": "20", "title": "Valid Parentheses", "difficulty": "Easy", "url": "https://leetcode.com/problems/valid-parentheses/"},
            {"id": "155", "title": "Min Stack", "difficulty": "Medium", "url": "https://leetcode.com/problems/min-stack/"},
            {"id": "739", "title": "Daily Temperatures", "difficulty": "Medium", "url": "https://leetcode.com/problems/daily-temperatures/"},
        ],
        "Tree": [
            {"id": "104", "title": "Maximum Depth of Binary Tree", "difficulty": "Easy", "url": "https://leetcode.com/problems/maximum-depth-of-binary-tree/"},
            {"id": "226", "title": "Invert Binary Tree", "difficulty": "Easy", "url": "https://leetcode.com/problems/invert-binary-tree/"},
            {"id": "102", "title": "Binary Tree Level Order Traversal", "difficulty": "Medium", "url": "https://leetcode.com/problems/binary-tree-level-order-traversal/"},
            {"id": "98", "title": "Validate Binary Search Tree", "difficulty": "Medium", "url": "https://leetcode.com/problems/validate-binary-search-tree/"},
        ],
        "Graph": [
            {"id": "200", "title": "Number of Islands", "difficulty": "Medium", "url": "https://leetcode.com/problems/number-of-islands/"},
            {"id": "133", "title": "Clone Graph", "difficulty": "Medium", "url": "https://leetcode.com/problems/clone-graph/"},
            {"id": "207", "title": "Course Schedule", "difficulty": "Medium", "url": "https://leetcode.com/problems/course-schedule/"},
        ],
        "Dynamic Programming": [
            {"id": "70", "title": "Climbing Stairs", "difficulty": "Easy", "url": "https://leetcode.com/problems/climbing-stairs/"},
            {"id": "198", "title": "House Robber", "difficulty": "Medium", "url": "https://leetcode.com/problems/house-robber/"},
            {"id": "322", "title": "Coin Change", "difficulty": "Medium", "url": "https://leetcode.com/problems/coin-change/"},
            {"id": "300", "title": "Longest Increasing Subsequence", "difficulty": "Medium", "url": "https://leetcode.com/problems/longest-increasing-subsequence/"},
        ],
        "Backtracking": [
            {"id": "78", "title": "Subsets", "difficulty": "Medium", "url": "https://leetcode.com/problems/subsets/"},
            {"id": "46", "title": "Permutations", "difficulty": "Medium", "url": "https://leetcode.com/problems/permutations/"},
            {"id": "39", "title": "Combination Sum", "difficulty": "Medium", "url": "https://leetcode.com/problems/combination-sum/"},
        ],
    }
    
    @staticmethod
    def generate_roadmap(
        db: Session,
        user_id: UUID,
        assessment: LeetCodeAssessment,
        target_weeks: int = 8
    ) -> Optional[LeetCodeRoadmap]:
        """Generate personalized coding roadmap"""
        
        # Deactivate old roadmaps
        db.query(LeetCodeRoadmap).filter(
            LeetCodeRoadmap.user_id == user_id,
            LeetCodeRoadmap.is_active == True
        ).update({"is_active": False})
        
        # Get weak topics from assessment
        weak_topics = assessment.weaknesses or []
        
        # Prioritize topics
        priority_topics = LeetCodeRoadmapGenerator._prioritize_topics(
            db,
            user_id,
            weak_topics,
            assessment.coding_level
        )
        
        # Generate weekly plan
        weekly_plan = LeetCodeRoadmapGenerator._generate_weekly_plan(
            priority_topics,
            target_weeks,
            assessment.coding_level
        )
        
        # Count total problems
        total_problems = sum(len(week['problems']) for week in weekly_plan)
        
        # Create roadmap
        roadmap = LeetCodeRoadmap(
            user_id=user_id,
            title=f"{target_weeks}-Week Personalized Coding Roadmap",
            roadmap_data={"weeks": weekly_plan},
            progress_data={},
            total_problems=total_problems,
            completed_problems=0,
            target_weeks=target_weeks,
            current_week=1,
            is_active=True
        )
        
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        
        return roadmap
    
    @staticmethod
    def _prioritize_topics(
        db: Session,
        user_id: UUID,
        weak_topics: List[Dict],
        coding_level: str
    ) -> List[str]:
        """Prioritize topics based on weakness and importance"""
        
        # Essential topics for placement
        essential_topics = [
            "Array", "String", "Hash Table", "Two Pointers",
            "Sliding Window", "Binary Search", "Linked List",
            "Stack", "Tree", "Graph", "Dynamic Programming"
        ]
        
        # Get user's topic stats
        topic_stats = db.query(LeetCodeTopicStats).filter(
            LeetCodeTopicStats.user_id == user_id
        ).all()
        
        solved_topics = {t.topic_name: t.solved_count for t in topic_stats}
        
        # Prioritize topics
        priority_list = []
        
        # Add weak essential topics first
        for topic in essential_topics:
            if solved_topics.get(topic, 0) < 10:
                priority_list.append(topic)
        
        # Add other weak topics
        for weak in weak_topics:
            topic_name = weak.get('name', '')
            if topic_name not in priority_list and topic_name in LeetCodeRoadmapGenerator.PROBLEM_BANK:
                priority_list.append(topic_name)
        
        # Limit to 8-10 topics for focused learning
        return priority_list[:10]
    
    @staticmethod
    def _generate_weekly_plan(
        priority_topics: List[str],
        weeks: int,
        coding_level: str
    ) -> List[Dict]:
        """Generate week-by-week problem plan"""
        
        weekly_plan = []
        topics_per_week = max(1, len(priority_topics) // weeks)
        
        week_number = 1
        topic_index = 0
        
        while week_number <= weeks and topic_index < len(priority_topics):
            week_topics = priority_topics[topic_index:topic_index + topics_per_week]
            
            week_problems = []
            
            for topic in week_topics:
                # Get problems for this topic
                problems = LeetCodeRoadmapGenerator.PROBLEM_BANK.get(topic, [])
                
                # Select problems based on coding level
                if coding_level in ['novice', 'beginner']:
                    selected = [p for p in problems if p['difficulty'] == 'Easy'][:3]
                elif coding_level == 'intermediate':
                    selected = [p for p in problems if p['difficulty'] in ['Easy', 'Medium']][:4]
                else:
                    selected = problems[:5]
                
                for problem in selected:
                    week_problems.append({
                        "id": problem['id'],
                        "title": problem['title'],
                        "difficulty": problem['difficulty'],
                        "topic": topic,
                        "url": problem['url'],
                        "reason": f"Strengthen {topic} fundamentals"
                    })
            
            weekly_plan.append({
                "week": week_number,
                "title": f"Week {week_number}: {', '.join(week_topics)}",
                "topics": week_topics,
                "problems": week_problems,
                "daily_target": len(week_problems) // 7 + 1
            })
            
            week_number += 1
            topic_index += topics_per_week
        
        return weekly_plan
