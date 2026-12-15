"""
Coding Roadmap Generation Service
Generates personalized learning roadmaps based on user data
"""

from typing import List, Dict, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class RoadmapGenerationService:
    """Service for generating personalized coding roadmaps"""
    
    # Topic hierarchy and progression
    TOPIC_HIERARCHY = {
        "beginner": [
            "Arrays",
            "Strings",
            "Hash Maps",
            "Sorting",
            "Searching"
        ],
        "intermediate": [
            "Linked Lists",
            "Stacks and Queues",
            "Binary Trees",
            "Binary Search",
            "Recursion and Backtracking"
        ],
        "advanced": [
            "Graphs",
            "Greedy Algorithms",
            "Dynamic Programming",
            "Heaps"
        ]
    }
    
    # Topics that should be covered in each phase
    PHASE_STRUCTURE = {
        1: {
            "name": "Foundation: Basic Data Structures",
            "topics": ["Arrays", "Strings", "Hash Maps", "Sorting"],
            "weeks": 2,
            "weekly_hours": 10,
            "difficulty": "Easy",
            "problems_target": 30,
            "description": "Master fundamental data structures and basic algorithms"
        },
        2: {
            "name": "Linear Structures: Lists & Stacks",
            "topics": ["Linked Lists", "Stacks and Queues", "Recursion and Backtracking"],
            "weeks": 2,
            "weekly_hours": 12,
            "difficulty": "Easy-Medium",
            "problems_target": 35,
            "description": "Learn linked lists, recursion patterns, and backtracking"
        },
        3: {
            "name": "Tree & Graph Traversal",
            "topics": ["Binary Trees", "Binary Search", "Graphs"],
            "weeks": 3,
            "weekly_hours": 15,
            "difficulty": "Medium",
            "problems_target": 40,
            "description": "Master tree/graph algorithms and common patterns"
        },
        4: {
            "name": "Advanced Algorithms",
            "topics": ["Dynamic Programming", "Greedy Algorithms", "Heaps"],
            "weeks": 2,
            "weekly_hours": 15,
            "difficulty": "Medium-Hard",
            "problems_target": 35,
            "description": "Learn DP patterns, greedy solutions, and optimization"
        }
    }
    
    @staticmethod
    def analyze_proficiency(topic_performance: Dict[str, Dict]) -> Tuple[List[str], List[str], List[str]]:
        """
        Analyze user proficiency and categorize topics
        
        Args:
            topic_performance: Dictionary of topic -> performance data
            
        Returns:
            Tuple of (weak_topics, strong_topics, target_topics)
        """
        weak_topics = []
        strong_topics = []
        target_topics = []
        
        for topic, data in topic_performance.items():
            score = data.get("proficiency_score", 0)
            level = data.get("proficiency_level", "beginner")
            
            if score < 40:
                weak_topics.append(topic)
            elif score > 70:
                strong_topics.append(topic)
            else:
                target_topics.append(topic)
        
        return weak_topics, strong_topics, target_topics
    
    
    @staticmethod
    def determine_level(stats: Dict) -> str:
        """
        Determine user's overall level based on statistics
        
        Args:
            stats: User statistics (problems solved, ratings, etc.)
            
        Returns:
            Level: 'beginner', 'intermediate', or 'advanced'
        """
        total_solved = stats.get("total_problems_solved", 0)
        easy_ratio = stats.get("easy_solved", 0) / max(total_solved, 1)
        medium_ratio = stats.get("medium_solved", 0) / max(total_solved, 1)
        hard_ratio = stats.get("hard_solved", 0) / max(total_solved, 1)
        
        if total_solved < 20:
            return "beginner"
        elif total_solved < 100:
            if hard_ratio < 0.1:
                return "intermediate"
            else:
                return "advanced"
        else:
            if hard_ratio > 0.3:
                return "advanced"
            elif medium_ratio > 0.4:
                return "intermediate"
            else:
                return "beginner"
    
    
    @staticmethod
    def generate_roadmap(
        stats: Dict,
        topic_performance: Dict[str, Dict],
        duration_weeks: int = 8
    ) -> Dict:
        """
        Generate personalized roadmap
        
        Args:
            stats: User statistics
            topic_performance: Topic performance data
            duration_weeks: Target duration for roadmap
            
        Returns:
            Roadmap structure with phases
        """
        # Determine level
        level = RoadmapGenerationService.determine_level(stats)
        
        # Analyze proficiency
        weak_topics, strong_topics, target_topics = RoadmapGenerationService.analyze_proficiency(
            topic_performance
        )
        
        # Generate phases based on level
        phases = []
        
        if level == "beginner":
            phases = RoadmapGenerationService._generate_beginner_roadmap(weak_topics, target_topics)
        elif level == "intermediate":
            phases = RoadmapGenerationService._generate_intermediate_roadmap(weak_topics, target_topics)
        else:
            phases = RoadmapGenerationService._generate_advanced_roadmap(weak_topics, target_topics)
        
        # Calculate dates
        start_date = datetime.utcnow()
        total_days = sum(phase["weeks"] * 7 for phase in phases)
        target_completion = start_date + timedelta(days=total_days)
        
        return {
            "title": f"{level.capitalize()} Coding Mastery Roadmap",
            "description": f"Personalized {total_days}-day learning path to master DSA",
            "difficulty_level": level,
            "total_phases": len(phases),
            "duration_days": total_days,
            "start_date": start_date,
            "target_completion_date": target_completion,
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
            "target_topics": target_topics,
            "phases": phases,
            "ai_reasoning": RoadmapGenerationService._generate_reasoning(
                level, weak_topics, strong_topics, total_solved=stats.get("total_problems_solved", 0)
            )
        }
    
    
    @staticmethod
    def _generate_beginner_roadmap(weak_topics: List[str], target_topics: List[str]) -> List[Dict]:
        """Generate roadmap for beginners"""
        phases = []
        
        for phase_num, phase_data in RoadmapGenerationService.PHASE_STRUCTURE.items():
            if phase_num > 2:  # Skip advanced phases for beginners
                continue
            
            phases.append({
                "phase_number": len(phases) + 1,
                "title": phase_data["name"],
                "description": phase_data["description"],
                "duration_days": phase_data["weeks"] * 7,
                "weekly_hours": phase_data["weekly_hours"],
                "topics": phase_data["topics"],
                "target_problems": phase_data["problems_target"],
                "difficulty_range": phase_data["difficulty"],
                "focus_areas": [t for t in phase_data["topics"] if t in weak_topics]
            })
        
        return phases
    
    
    @staticmethod
    def _generate_intermediate_roadmap(weak_topics: List[str], target_topics: List[str]) -> List[Dict]:
        """Generate roadmap for intermediate users"""
        phases = []
        
        for phase_num in [2, 3, 4]:
            phase_data = RoadmapGenerationService.PHASE_STRUCTURE[phase_num]
            
            phases.append({
                "phase_number": len(phases) + 1,
                "title": phase_data["name"],
                "description": phase_data["description"],
                "duration_days": phase_data["weeks"] * 7,
                "weekly_hours": phase_data["weekly_hours"],
                "topics": phase_data["topics"],
                "target_problems": phase_data["problems_target"],
                "difficulty_range": phase_data["difficulty"],
                "focus_areas": [t for t in phase_data["topics"] if t in weak_topics]
            })
        
        return phases
    
    
    @staticmethod
    def _generate_advanced_roadmap(weak_topics: List[str], target_topics: List[str]) -> List[Dict]:
        """Generate roadmap for advanced users"""
        phases = []
        
        # Phase 1: Deep dive into weak areas
        phase1_topics = weak_topics if weak_topics else ["Graphs", "Dynamic Programming"]
        phases.append({
            "phase_number": 1,
            "title": "Deep Dive: Problem Weak Areas",
            "description": "Focus on mastering topics with lower proficiency",
            "duration_days": 14,
            "weekly_hours": 15,
            "topics": phase1_topics,
            "target_problems": 40,
            "difficulty_range": "Medium-Hard",
            "focus_areas": weak_topics
        })
        
        # Phase 2: System design and optimization
        phases.append({
            "phase_number": 2,
            "title": "System Design & Optimization",
            "description": "Learn design patterns and optimize complex solutions",
            "duration_days": 14,
            "weekly_hours": 12,
            "topics": ["Dynamic Programming", "Greedy Algorithms", "Graphs"],
            "target_problems": 25,
            "difficulty_range": "Hard",
            "focus_areas": []
        })
        
        return phases
    
    
    @staticmethod
    def _generate_reasoning(level: str, weak_topics: List[str], strong_topics: List[str], total_solved: int) -> str:
        """Generate AI reasoning for the roadmap"""
        reasoning_parts = [
            f"Based on your profile ({total_solved} problems solved),"
        ]
        
        if weak_topics:
            reasoning_parts.append(f"we identified weak areas in {', '.join(weak_topics[:2])}.")
        
        if strong_topics:
            reasoning_parts.append(f"You excel in {', '.join(strong_topics[:2])}.")
        
        if level == "beginner":
            reasoning_parts.append("This roadmap builds strong fundamentals before moving to advanced topics.")
        elif level == "intermediate":
            reasoning_parts.append("This roadmap bridges intermediate to advanced DSA concepts.")
        else:
            reasoning_parts.append("This roadmap focuses on optimization and mastering hard problems.")
        
        return " ".join(reasoning_parts)
    
    
    @staticmethod
    def get_topic_prerequisites(topic: str) -> List[str]:
        """
        Get prerequisite topics for a given topic
        
        Args:
            topic: Topic name
            
        Returns:
            List of prerequisite topics
        """
        prerequisites = {
            "Arrays": [],
            "Strings": ["Arrays"],
            "Hash Maps": ["Arrays"],
            "Sorting": ["Arrays"],
            "Searching": ["Arrays", "Sorting"],
            "Linked Lists": ["Arrays"],
            "Stacks and Queues": ["Linked Lists"],
            "Recursion and Backtracking": ["Stacks and Queues"],
            "Binary Trees": ["Recursion and Backtracking"],
            "Binary Search": ["Searching", "Arrays"],
            "Graphs": ["Recursion and Backtracking", "Stacks and Queues"],
            "Greedy Algorithms": ["Sorting", "Arrays"],
            "Dynamic Programming": ["Recursion and Backtracking"],
            "Heaps": ["Binary Trees"],
        }
        
        return prerequisites.get(topic, [])
    
    
    @staticmethod
    def suggest_next_topic(current_topic: str, completed_topics: List[str]) -> List[str]:
        """
        Suggest next topics to learn
        
        Args:
            current_topic: Currently learning topic
            completed_topics: List of completed topics
            
        Returns:
            List of suggested next topics
        """
        # Get topics that depend on current topic
        dependent_topics = []
        
        for topic, prereqs in {
            "Arrays": [],
            "Strings": ["Arrays"],
            "Hash Maps": ["Arrays"],
            "Sorting": ["Arrays"],
            "Searching": ["Arrays", "Sorting"],
            "Linked Lists": ["Arrays"],
            "Stacks and Queues": ["Linked Lists"],
            "Recursion and Backtracking": ["Stacks and Queues"],
            "Binary Trees": ["Recursion and Backtracking"],
            "Binary Search": ["Searching", "Arrays"],
            "Graphs": ["Recursion and Backtracking", "Stacks and Queues"],
            "Greedy Algorithms": ["Sorting", "Arrays"],
            "Dynamic Programming": ["Recursion and Backtracking"],
            "Heaps": ["Binary Trees"],
        }.items():
            if current_topic in prereqs and all(req in completed_topics + [current_topic] for req in prereqs):
                dependent_topics.append(topic)
        
        return dependent_topics
