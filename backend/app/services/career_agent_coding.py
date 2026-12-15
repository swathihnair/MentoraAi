"""
Career Agent for Coding Intelligence
Analyzes LeetCode profile and generates career recommendations
"""

from typing import Dict, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CareerAgentCoding:
    """Career Agent for coding-related decisions and recommendations"""
    
    # Skill level thresholds
    BEGINNER_THRESHOLD = 50
    INTERMEDIATE_THRESHOLD = 150
    ADVANCED_THRESHOLD = 400
    EXPERT_THRESHOLD = 800
    
    # Topic categories
    FUNDAMENTAL_TOPICS = [
        "arrays", "strings", "hash_map", "linked_list", "stack", "queue"
    ]
    
    INTERMEDIATE_TOPICS = [
        "binary_tree", "bst", "graph", "dfs", "bfs", "heap", "trie"
    ]
    
    ADVANCED_TOPICS = [
        "dynamic_programming", "greedy", "backtracking", "segment_tree",
        "union_find", "topological_sort"
    ]
    
    INTERVIEW_TOPICS = [
        "arrays", "linked_list", "trees", "graphs", "dynamic_programming",
        "strings", "sorting", "binary_search"
    ]

    @staticmethod
    def assess_skill_level(total_problems: int, difficulty_distribution: Dict) -> Dict:
        """
        Assess overall coding skill level
        
        Args:
            total_problems: Total problems solved
            difficulty_distribution: Dict with easy_solved, medium_solved, hard_solved
            
        Returns:
            Assessment dictionary with level and details
        """
        easy = difficulty_distribution.get("easy_solved", 0)
        medium = difficulty_distribution.get("medium_solved", 0)
        hard = difficulty_distribution.get("hard_solved", 0)
        
        # Calculate skill score (weighted)
        skill_score = (easy * 1) + (medium * 2) + (hard * 3)
        
        if total_problems < CareerAgentCoding.BEGINNER_THRESHOLD:
            level = "Beginner"
            level_code = 1
        elif total_problems < CareerAgentCoding.INTERMEDIATE_THRESHOLD:
            level = "Intermediate"
            level_code = 2
        elif total_problems < CareerAgentCoding.ADVANCED_THRESHOLD:
            level = "Advanced"
            level_code = 3
        elif total_problems < CareerAgentCoding.EXPERT_THRESHOLD:
            level = "Expert"
            level_code = 4
        else:
            level = "Master"
            level_code = 5
        
        return {
            "level": level,
            "level_code": level_code,
            "total_problems": total_problems,
            "skill_score": skill_score,
            "easy_ratio": round((easy / total_problems * 100), 1) if total_problems > 0 else 0,
            "medium_ratio": round((medium / total_problems * 100), 1) if total_problems > 0 else 0,
            "hard_ratio": round((hard / total_problems * 100), 1) if total_problems > 0 else 0,
        }

    @staticmethod
    def identify_career_paths(skill_assessment: Dict) -> List[Dict]:
        """
        Identify suitable career paths based on skill level
        
        Args:
            skill_assessment: Output from assess_skill_level
            
        Returns:
            List of suitable career paths with details
        """
        level_code = skill_assessment["level_code"]
        total_problems = skill_assessment["total_problems"]
        
        career_paths = []
        
        # Entry-level paths (Beginner)
        if level_code <= 1:
            career_paths = [
                {
                    "path": "Junior Developer",
                    "fit": "High",
                    "requirements": "Build fundamentals, practice more easy/medium problems",
                    "timeline": "6-12 months",
                    "focus_areas": CareerAgentCoding.FUNDAMENTAL_TOPICS
                },
                {
                    "path": "Internship Ready",
                    "fit": "Medium",
                    "requirements": "Solve 50+ more problems, focus on common patterns",
                    "timeline": "3-6 months",
                    "focus_areas": ["arrays", "strings", "hash_map"]
                }
            ]
        
        # Mid-level paths (Intermediate)
        elif level_code == 2:
            career_paths = [
                {
                    "path": "Software Engineer",
                    "fit": "High",
                    "requirements": "Strong fundamentals achieved, expand to advanced topics",
                    "timeline": "6-12 months",
                    "focus_areas": CareerAgentCoding.INTERMEDIATE_TOPICS
                },
                {
                    "path": "FAANG Interview Ready",
                    "fit": "Medium",
                    "requirements": "Practice interview-specific patterns, solve more hard problems",
                    "timeline": "3-6 months",
                    "focus_areas": CareerAgentCoding.INTERVIEW_TOPICS
                },
                {
                    "path": "Backend Developer",
                    "fit": "High",
                    "requirements": "Focus on system design, data structures, algorithms",
                    "timeline": "6-12 months",
                    "focus_areas": ["graphs", "trees", "dynamic_programming"]
                }
            ]
        
        # Senior-level paths (Advanced)
        elif level_code == 3:
            career_paths = [
                {
                    "path": "Senior Engineer",
                    "fit": "High",
                    "requirements": "Master advanced algorithms, consider specialization",
                    "timeline": "12-24 months",
                    "focus_areas": CareerAgentCoding.ADVANCED_TOPICS
                },
                {
                    "path": "FAANG Ready",
                    "fit": "High",
                    "requirements": "Excellent interview preparation, final polish",
                    "timeline": "2-4 months",
                    "focus_areas": ["mock_interviews", "system_design"]
                },
                {
                    "path": "Competitive Programmer",
                    "fit": "High",
                    "requirements": "Participate in contests, focus on optimization",
                    "timeline": "Ongoing",
                    "focus_areas": ["algorithms", "optimization", "math"]
                }
            ]
        
        # Expert paths
        elif level_code >= 4:
            career_paths = [
                {
                    "path": "Tech Lead",
                    "fit": "High",
                    "requirements": "Leadership skills, mentoring, system design mastery",
                    "timeline": "Ongoing",
                    "focus_areas": ["leadership", "architecture", "mentoring"]
                },
                {
                    "path": "Research Engineer",
                    "fit": "High",
                    "requirements": "Advanced algorithms, academic contributions",
                    "timeline": "Ongoing",
                    "focus_areas": ["research", "papers", "innovation"]
                },
                {
                    "path": "Competitive Champion",
                    "fit": "High",
                    "requirements": "Pursue competitive programming titles",
                    "timeline": "Ongoing",
                    "focus_areas": ["contests", "optimization"]
                }
            ]
        
        return career_paths

    @staticmethod
    def generate_learning_roadmap(skill_assessment: Dict, 
                                 difficulty_ratio: Dict) -> Dict:
        """
        Generate personalized learning roadmap
        
        Args:
            skill_assessment: Skill level assessment
            difficulty_ratio: Distribution of solved problems
            
        Returns:
            Personalized roadmap with phases
        """
        level_code = skill_assessment["level_code"]
        total_problems = skill_assessment["total_problems"]
        hard_ratio = difficulty_ratio.get("hard_ratio", 0)
        
        roadmap = {
            "current_level": skill_assessment["level"],
            "target_level": "",
            "phases": [],
            "estimated_duration": "",
            "total_problems_to_solve": 0
        }
        
        if level_code == 1:
            roadmap["target_level"] = "Intermediate"
            roadmap["estimated_duration"] = "3-6 months"
            roadmap["total_problems_to_solve"] = CareerAgentCoding.INTERMEDIATE_THRESHOLD - total_problems
            
            roadmap["phases"] = [
                {
                    "phase": 1,
                    "name": "Fundamentals Mastery",
                    "duration": "1-2 months",
                    "topics": CareerAgentCoding.FUNDAMENTAL_TOPICS,
                    "target_problems": 75,
                    "difficulty": "60% Easy, 40% Medium",
                    "description": "Master core data structures and basic algorithms"
                },
                {
                    "phase": 2,
                    "name": "Pattern Recognition",
                    "duration": "1-2 months",
                    "topics": ["two_pointers", "sliding_window", "prefix_sum"],
                    "target_problems": 75,
                    "difficulty": "30% Easy, 60% Medium, 10% Hard",
                    "description": "Learn common problem-solving patterns"
                },
                {
                    "phase": 3,
                    "name": "Interview Preparation",
                    "duration": "1-2 months",
                    "topics": CareerAgentCoding.INTERVIEW_TOPICS,
                    "target_problems": 50,
                    "difficulty": "20% Easy, 50% Medium, 30% Hard",
                    "description": "Practice interview-focused problems"
                }
            ]
        
        elif level_code == 2:
            roadmap["target_level"] = "Advanced"
            roadmap["estimated_duration"] = "6-12 months"
            roadmap["total_problems_to_solve"] = CareerAgentCoding.ADVANCED_THRESHOLD - total_problems
            
            roadmap["phases"] = [
                {
                    "phase": 1,
                    "name": "Advanced Data Structures",
                    "duration": "2-3 months",
                    "topics": CareerAgentCoding.INTERMEDIATE_TOPICS,
                    "target_problems": 100,
                    "difficulty": "10% Easy, 50% Medium, 40% Hard",
                    "description": "Master trees, graphs, and advanced structures"
                },
                {
                    "phase": 2,
                    "name": "Algorithm Optimization",
                    "duration": "2-3 months",
                    "topics": CareerAgentCoding.ADVANCED_TOPICS,
                    "target_problems": 100,
                    "difficulty": "5% Easy, 40% Medium, 55% Hard",
                    "description": "Deep dive into dynamic programming and optimization"
                },
                {
                    "phase": 3,
                    "name": "System Design",
                    "duration": "2-3 months",
                    "topics": ["system_design", "distributed_systems", "databases"],
                    "target_problems": 50,
                    "difficulty": "Design-focused problems",
                    "description": "Prepare for system design interviews"
                }
            ]
        
        elif level_code >= 3:
            roadmap["target_level"] = "Expert/Master"
            roadmap["estimated_duration"] = "12+ months"
            roadmap["total_problems_to_solve"] = max(0, CareerAgentCoding.EXPERT_THRESHOLD - total_problems)
            
            roadmap["phases"] = [
                {
                    "phase": 1,
                    "name": "Specialization",
                    "duration": "3-4 months",
                    "topics": ["system_design", "competitive_programming"],
                    "target_problems": 50,
                    "difficulty": "Advanced specialization",
                    "description": "Choose and specialize in an area"
                },
                {
                    "phase": 2,
                    "name": "Leadership Development",
                    "duration": "Ongoing",
                    "topics": ["mentoring", "architecture", "technical_leadership"],
                    "target_problems": 0,
                    "difficulty": "Leadership-focused",
                    "description": "Develop leadership and mentoring skills"
                },
                {
                    "phase": 3,
                    "name": "Continuous Growth",
                    "duration": "Ongoing",
                    "topics": ["research", "innovation", "competitive_contests"],
                    "target_problems": 0,
                    "difficulty": "Cutting-edge challenges",
                    "description": "Stay ahead with latest technologies and challenges"
                }
            ]
        
        return roadmap

    @staticmethod
    def identify_weak_areas(leetcode_profile: Dict) -> List[Dict]:
        """
        Identify weak areas based on problem distribution
        
        Args:
            leetcode_profile: LeetCode profile data
            
        Returns:
            List of weak areas with recommendations
        """
        weak_areas = []
        
        # Analyze hard problem performance
        hard_ratio = (leetcode_profile.get("hard_solved", 0) / 
                     max(1, leetcode_profile.get("total_solved", 1))) * 100
        
        if hard_ratio < 5:
            weak_areas.append({
                "area": "Hard Problem Solving",
                "severity": "High",
                "current": f"{hard_ratio:.1f}% hard problems solved",
                "recommendation": "Start solving more hard problems to build advanced skills",
                "action_items": [
                    "Solve 5-10 hard problems per week",
                    "Focus on hard problem patterns",
                    "Review advanced algorithm tutorials",
                    "Join coding contests"
                ]
            })
        
        # Analyze medium problem performance
        medium_ratio = (leetcode_profile.get("medium_solved", 0) / 
                       max(1, leetcode_profile.get("total_solved", 1))) * 100
        
        if medium_ratio < 30:
            weak_areas.append({
                "area": "Medium Problem Proficiency",
                "severity": "Medium",
                "current": f"{medium_ratio:.1f}% medium problems solved",
                "recommendation": "Build stronger fundamentals before moving to hard problems",
                "action_items": [
                    "Complete 50+ medium problems",
                    "Focus on problem patterns",
                    "Time yourself while solving",
                    "Review optimal solutions"
                ]
            })
        
        # Acceptance rate analysis
        acceptance_rate = leetcode_profile.get("acceptance_rate", 0)
        
        if acceptance_rate < 50:
            weak_areas.append({
                "area": "Solution Quality",
                "severity": "Medium",
                "current": f"{acceptance_rate:.1f}% acceptance rate",
                "recommendation": "Improve solution quality and reduce submission attempts",
                "action_items": [
                    "Analyze failed submissions",
                    "Study editorial solutions",
                    "Practice problem-solving approach",
                    "Build debugging skills"
                ]
            })
        
        return weak_areas

    @staticmethod
    def generate_interview_prep_plan(leetcode_profile: Dict) -> Dict:
        """
        Generate FAANG interview preparation plan
        
        Args:
            leetcode_profile: LeetCode profile data
            
        Returns:
            Interview preparation plan
        """
        total_problems = leetcode_profile.get("total_solved", 0)
        hard_ratio = (leetcode_profile.get("hard_solved", 0) / 
                     max(1, total_problems)) * 100
        
        # Assess readiness
        if total_problems < 100:
            readiness = "Not Ready"
            timeline = "6-12 months"
        elif total_problems < 300 or hard_ratio < 10:
            readiness = "Early Stage"
            timeline = "3-6 months"
        elif total_problems < 500 or hard_ratio < 20:
            readiness = "On Track"
            timeline = "1-3 months"
        else:
            readiness = "Ready"
            timeline = "2-4 weeks"
        
        return {
            "current_readiness": readiness,
            "estimated_timeline": timeline,
            "focus_areas": CareerAgentCoding.INTERVIEW_TOPICS,
            "week_by_week_plan": [
                {
                    "week": "Week 1-2",
                    "focus": "Arrays & Strings",
                    "problems": 10,
                    "difficulty": "Medium"
                },
                {
                    "week": "Week 3-4",
                    "focus": "Linked Lists & Trees",
                    "problems": 10,
                    "difficulty": "Medium"
                },
                {
                    "week": "Week 5-6",
                    "focus": "Graphs & BFS/DFS",
                    "problems": 10,
                    "difficulty": "Medium-Hard"
                },
                {
                    "week": "Week 7-8",
                    "focus": "Dynamic Programming",
                    "problems": 10,
                    "difficulty": "Hard"
                },
                {
                    "week": "Week 9-10",
                    "focus": "System Design",
                    "problems": 5,
                    "difficulty": "Advanced"
                },
                {
                    "week": "Week 11+",
                    "focus": "Mock Interviews",
                    "problems": 2,
                    "difficulty": "Full Round"
                }
            ],
            "must_solve_problems": [
                "Two Sum", "Add Two Numbers", "LRU Cache",
                "Merge K Sorted Lists", "Median of Two Sorted Arrays",
                "Trapping Rain Water", "Number of Islands", "Word Ladder",
                "Longest Consecutive", "Coin Change"
            ],
            "resources": [
                "LeetCode Premium (for company-specific questions)",
                "Blind 75 (essentials list)",
                "NeetCode roadmap (structured learning)",
                "SystemDesignPrimer (for system design)"
            ]
        }

    @staticmethod
    def generate_full_career_recommendation(leetcode_profile: Dict) -> Dict:
        """
        Generate comprehensive career recommendation
        
        Args:
            leetcode_profile: LeetCode profile data
            
        Returns:
            Complete career recommendation
        """
        difficulty_dist = {
            "easy_solved": leetcode_profile.get("easy_solved", 0),
            "medium_solved": leetcode_profile.get("medium_solved", 0),
            "hard_solved": leetcode_profile.get("hard_solved", 0)
        }
        
        skill_assessment = CareerAgentCoding.assess_skill_level(
            leetcode_profile.get("total_solved", 0),
            difficulty_dist
        )
        
        career_paths = CareerAgentCoding.identify_career_paths(skill_assessment)
        roadmap = CareerAgentCoding.generate_learning_roadmap(
            skill_assessment,
            skill_assessment
        )
        weak_areas = CareerAgentCoding.identify_weak_areas(leetcode_profile)
        interview_plan = CareerAgentCoding.generate_interview_prep_plan(leetcode_profile)
        
        return {
            "profile_summary": {
                "total_problems_solved": leetcode_profile.get("total_solved", 0),
                "acceptance_rate": leetcode_profile.get("acceptance_rate", 0),
                "assessment_date": datetime.utcnow().isoformat()
            },
            "skill_assessment": skill_assessment,
            "recommended_career_paths": career_paths,
            "learning_roadmap": roadmap,
            "weak_areas": weak_areas,
            "faang_interview_prep": interview_plan,
            "next_actions": CareerAgentCoding._generate_next_actions(skill_assessment)
        }

    @staticmethod
    def _generate_next_actions(skill_assessment: Dict) -> List[str]:
        """Generate prioritized next actions"""
        level_code = skill_assessment["level_code"]
        
        if level_code == 1:
            return [
                "Solve 10 more easy problems",
                "Learn fundamental data structures",
                "Practice basic array/string problems",
                "Complete one medium problem daily",
                "Study solution approaches for failed problems"
            ]
        elif level_code == 2:
            return [
                "Solve 5 more medium problems",
                "Start learning trees and graphs",
                "Practice interview patterns",
                "Take a mock interview",
                "Build a project using data structures"
            ]
        elif level_code == 3:
            return [
                "Solve 10 hard problems",
                "Master dynamic programming",
                "Study system design",
                "Participate in contests",
                "Prepare for FAANG interviews"
            ]
        else:
            return [
                "Pursue competitive programming titles",
                "Consider research or academic work",
                "Mentor junior developers",
                "Build open-source projects",
                "Explore specialized domains"
            ]
