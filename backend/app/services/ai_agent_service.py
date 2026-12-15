"""
AI Agent Service for Mentora AI
Handles automatic roadmap generation, profile analysis, and personalized recommendations
Uses Grok AI API for intelligent processing
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
import requests
from datetime import datetime

logger = logging.getLogger(__name__)

class AIAgentService:
    """
    AI Agent service using Grok API
    Handles:
    - Automatic roadmap generation based on dream role and LeetCode profile
    - Profile analysis and skill assessment
    - Personalized learning recommendations
    - Career path suggestions
    """
    
    def __init__(self):
        self.grok_api_key = os.getenv("GROK_API_KEY")
        self.grok_api_url = "https://api.x.ai/v1"
        self.model = "grok-beta"
        
        if not self.grok_api_key:
            logger.warning("GROK_API_KEY not configured. AI Agent features will be limited.")
    
    def generate_roadmap_for_dream_role(
        self, 
        dream_role: str, 
        leetcode_username: Optional[str] = None,
        leetcode_stats: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate a personalized learning roadmap based on dream role and optionally LeetCode profile
        
        Args:
            dream_role: The career goal (e.g., 'software-engineer', 'faang-engineer')
            leetcode_username: Optional LeetCode username
            leetcode_stats: Optional LeetCode profile statistics
            
        Returns:
            Dictionary with roadmap structure
        """
        try:
            if not self.grok_api_key:
                logger.warning("Grok API key not configured. Using template roadmap.")
                return self._get_template_roadmap(dream_role)
            
            # Build context from LeetCode data if available
            context = f"Dream Role: {dream_role}\n"
            if leetcode_username:
                context += f"LeetCode Username: {leetcode_username}\n"
            if leetcode_stats:
                context += f"LeetCode Stats: {json.dumps(leetcode_stats, indent=2)}\n"
            
            prompt = f"""
You are an expert coding mentor and career coach. Generate a detailed, personalized learning roadmap.

{context}

Create a 4-phase roadmap with:
1. Phase goals and expected timeline
2. Key topics and skills to master
3. Specific LeetCode problem recommendations (with difficulty)
4. Projects to build
5. Milestones and checkpoints

Format as JSON with this structure:
{{
    "title": "Roadmap Title",
    "description": "Brief description",
    "phases": [
        {{
            "number": 1,
            "title": "Phase Title",
            "description": "What will be learned",
            "duration_weeks": 4,
            "topics": ["Topic1", "Topic2"],
            "problems_count": 25,
            "difficulty": "Easy",
            "problems": ["problem-name-1", "problem-name-2"],
            "projects": ["Build project X"],
            "checkpoints": ["Checkpoint 1"]
        }}
    ],
    "total_weeks": 16,
    "estimated_hours_per_week": 15
}}

Ensure the roadmap is achievable, specific, and tailored to the dream role.
"""
            
            response = self._call_grok_api(prompt)
            
            if response:
                try:
                    roadmap = json.loads(response)
                    logger.info(f"Generated roadmap for {dream_role} using Grok AI")
                    return roadmap
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse Grok response as JSON. Using template roadmap.")
                    return self._get_template_roadmap(dream_role)
            else:
                logger.warning(f"Grok API returned empty response. Using template roadmap.")
                return self._get_template_roadmap(dream_role)
        
        except Exception as e:
            logger.error(f"Error generating roadmap with AI: {str(e)}")
            return self._get_template_roadmap(dream_role)
    
    def analyze_profile(
        self, 
        leetcode_username: str, 
        leetcode_stats: Dict[str, Any],
        dream_role: str
    ) -> Dict[str, Any]:
        """
        Analyze a user's coding profile and provide insights
        
        Args:
            leetcode_username: LeetCode username
            leetcode_stats: LeetCode statistics
            dream_role: User's career goal
            
        Returns:
            Analysis results with strengths, weaknesses, recommendations
        """
        try:
            if not self.grok_api_key:
                logger.warning("Grok API key not configured. Using basic analysis.")
                return self._get_basic_analysis(leetcode_stats, dream_role)
            
            stats_summary = json.dumps(leetcode_stats, indent=2)
            
            prompt = f"""
Analyze this coder's profile and provide personalized feedback:

LeetCode Username: {leetcode_username}
Statistics:
{stats_summary}

Dream Role: {dream_role}

Provide analysis in JSON format:
{{
    "skill_level": "Beginner/Intermediate/Advanced",
    "strengths": ["Strength 1", "Strength 2"],
    "weaknesses": ["Weakness 1", "Weakness 2"],
    "topic_gaps": ["Topic 1", "Topic 2"],
    "recommendations": ["Recommendation 1", "Recommendation 2"],
    "time_to_goal_months": 3,
    "confidence_score": 0.85,
    "next_steps": ["Step 1", "Step 2"]
}}

Be specific and actionable in recommendations.
"""
            
            response = self._call_grok_api(prompt)
            
            if response:
                try:
                    analysis = json.loads(response)
                    logger.info(f"Generated profile analysis for {leetcode_username}")
                    return analysis
                except json.JSONDecodeError:
                    logger.error("Failed to parse analysis response as JSON")
                    return self._get_basic_analysis(leetcode_stats, dream_role)
            else:
                return self._get_basic_analysis(leetcode_stats, dream_role)
        
        except Exception as e:
            logger.error(f"Error analyzing profile: {str(e)}")
            return self._get_basic_analysis(leetcode_stats, dream_role)
    
    def generate_learning_plan(
        self, 
        user_id: str,
        dream_role: str,
        available_hours_per_week: int,
        leetcode_stats: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate a detailed weekly learning plan
        
        Args:
            user_id: User ID
            dream_role: Career goal
            available_hours_per_week: Hours available for studying
            leetcode_stats: Optional LeetCode stats
            
        Returns:
            Weekly learning plan
        """
        try:
            if not self.grok_api_key:
                return self._get_template_learning_plan(available_hours_per_week)
            
            prompt = f"""
Create a weekly learning plan for a student targeting: {dream_role}

Available hours per week: {available_hours_per_week}
{f"Current LeetCode progress: {json.dumps(leetcode_stats)}" if leetcode_stats else ""}

Generate a realistic, achievable weekly schedule:
{{
    "week_1": {{
        "monday": {{"topic": "Arrays & Strings", "hours": 2, "resources": ["LeetCode Easy"]}},
        "tuesday": {{"topic": "Arrays & Strings Practice", "hours": 2, "resources": ["Solve 5 problems"]}},
        ...
        "sunday": {{"topic": "Review & Consolidate", "hours": 1, "resources": ["Practice weak areas"]}}
    }},
    "total_hours": {available_hours_per_week},
    "checkpoints": ["Checkpoint 1", "Checkpoint 2"]
}}

Make it specific, time-boxed, and progressive.
"""
            
            response = self._call_grok_api(prompt)
            
            if response:
                try:
                    plan = json.loads(response)
                    return plan
                except json.JSONDecodeError:
                    return self._get_template_learning_plan(available_hours_per_week)
            
            return self._get_template_learning_plan(available_hours_per_week)
        
        except Exception as e:
            logger.error(f"Error generating learning plan: {str(e)}")
            return self._get_template_learning_plan(available_hours_per_week)
    
    def get_career_recommendations(
        self,
        leetcode_username: str,
        leetcode_stats: Dict[str, Any],
        profile_data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Get career path recommendations based on coding profile
        
        Args:
            leetcode_username: LeetCode username
            leetcode_stats: LeetCode statistics
            profile_data: Optional additional profile information
            
        Returns:
            Career recommendations
        """
        try:
            if not self.grok_api_key:
                return self._get_basic_recommendations(leetcode_stats)
            
            stats_str = json.dumps(leetcode_stats, indent=2)
            profile_str = json.dumps(profile_data) if profile_data else ""
            
            prompt = f"""
Based on this coder's profile, recommend suitable career paths and companies:

LeetCode: {leetcode_username}
Stats:
{stats_str}

{f"Profile: {profile_str}" if profile_str else ""}

Provide recommendations in JSON:
{{
    "suitable_roles": [
        {{"role": "Role Name", "match_score": 0.9, "reason": "Why suitable"}},
    ],
    "target_companies": [
        {{"company": "Company", "difficulty": "Hard", "preparation_weeks": 12}},
    ],
    "salary_range": {{"min": 100000, "max": 250000, "currency": "USD"}},
    "preparation_plan": "3-month plan to get ready",
    "next_steps": ["Step 1", "Step 2"]
}}

Be specific about companies and salaries relevant to the coder's level.
"""
            
            response = self._call_grok_api(prompt)
            
            if response:
                try:
                    recommendations = json.loads(response)
                    return recommendations
                except json.JSONDecodeError:
                    return self._get_basic_recommendations(leetcode_stats)
            
            return self._get_basic_recommendations(leetcode_stats)
        
        except Exception as e:
            logger.error(f"Error generating career recommendations: {str(e)}")
            return self._get_basic_recommendations(leetcode_stats)
    
    def _call_grok_api(self, prompt: str) -> Optional[str]:
        """
        Call Grok API with given prompt
        
        Args:
            prompt: Prompt to send to Grok
            
        Returns:
            Response text or None if failed
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert coding mentor and career coach. Provide detailed, actionable advice in JSON format when requested."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            response = requests.post(
                f"{self.grok_api_url}/chat/completions",
                json=data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "")
            else:
                logger.error(f"Grok API error: {response.status_code} - {response.text}")
                return None
        
        except requests.exceptions.Timeout:
            logger.error("Grok API request timed out")
            return None
        except Exception as e:
            logger.error(f"Error calling Grok API: {str(e)}")
            return None
    
    def _get_template_roadmap(self, dream_role: str) -> Dict[str, Any]:
        """Get a template roadmap when AI is not available"""
        
        roadmaps = {
            "software-engineer": {
                "title": "Software Engineer Roadmap",
                "description": "Build foundational skills to become a versatile software engineer",
                "phases": [
                    {
                        "number": 1,
                        "title": "Foundation: Core Data Structures",
                        "description": "Master arrays, strings, and hash maps - the building blocks",
                        "duration_weeks": 2,
                        "topics": ["Arrays", "Strings", "Hash Maps"],
                        "problems_count": 25,
                        "difficulty": "Easy"
                    },
                    {
                        "number": 2,
                        "title": "Essential Algorithms",
                        "description": "Learn sorting, searching, and basic recursion",
                        "duration_weeks": 2,
                        "topics": ["Sorting", "Searching", "Recursion"],
                        "problems_count": 30,
                        "difficulty": "Easy-Medium"
                    },
                    {
                        "number": 3,
                        "title": "Intermediate Structures",
                        "description": "Linked lists, stacks, queues, and trees",
                        "duration_weeks": 3,
                        "topics": ["Linked Lists", "Stacks", "Queues", "Binary Trees"],
                        "problems_count": 35,
                        "difficulty": "Medium"
                    },
                    {
                        "number": 4,
                        "title": "Advanced Problem Solving",
                        "description": "Dynamic Programming, Graphs, and Optimization",
                        "duration_weeks": 3,
                        "topics": ["Dynamic Programming", "Graphs", "Greedy"],
                        "problems_count": 35,
                        "difficulty": "Medium-Hard"
                    }
                ],
                "total_weeks": 10,
                "estimated_hours_per_week": 15
            },
            "faang-engineer": {
                "title": "FAANG Interview Preparation",
                "description": "Targeted preparation for FAANG company interviews",
                "phases": [
                    {
                        "number": 1,
                        "title": "Interview Essentials",
                        "description": "Arrays, strings, and hash maps - most common in interviews",
                        "duration_weeks": 2,
                        "topics": ["Arrays", "Strings", "Hash Maps"],
                        "problems_count": 30,
                        "difficulty": "Medium"
                    },
                    {
                        "number": 2,
                        "title": "Tree & Graph Mastery",
                        "description": "Binary trees, BST, and graph problems",
                        "duration_weeks": 2,
                        "topics": ["Binary Trees", "Binary Search Trees", "Graphs"],
                        "problems_count": 35,
                        "difficulty": "Medium"
                    },
                    {
                        "number": 3,
                        "title": "Advanced Algorithms",
                        "description": "DP patterns and optimization techniques",
                        "duration_weeks": 2,
                        "topics": ["Dynamic Programming", "Backtracking"],
                        "problems_count": 35,
                        "difficulty": "Hard"
                    },
                    {
                        "number": 4,
                        "title": "Mock Interviews & Polish",
                        "description": "System design and interview simulation",
                        "duration_weeks": 2,
                        "topics": ["System Design", "Mock Interviews"],
                        "problems_count": 20,
                        "difficulty": "Hard"
                    }
                ],
                "total_weeks": 8,
                "estimated_hours_per_week": 20
            }
        }
        
        return roadmaps.get(dream_role, roadmaps["software-engineer"])
    
    def _get_basic_analysis(self, leetcode_stats: Dict, dream_role: str) -> Dict[str, Any]:
        """Get basic analysis when AI is not available"""
        
        total_solved = leetcode_stats.get("total_solved", 0)
        
        if total_solved < 10:
            level = "Beginner"
            confidence = 0.3
        elif total_solved < 50:
            level = "Intermediate"
            confidence = 0.6
        else:
            level = "Advanced"
            confidence = 0.85
        
        return {
            "skill_level": level,
            "strengths": ["Problem solving", "Learning ability"],
            "weaknesses": ["Experience", "Interview preparation"],
            "topic_gaps": ["Dynamic Programming", "System Design"],
            "recommendations": ["Practice medium-hard problems", "Learn system design"],
            "time_to_goal_months": 3,
            "confidence_score": confidence,
            "next_steps": ["Set daily coding goal", "Join coding community"]
        }
    
    def _get_basic_recommendations(self, leetcode_stats: Dict) -> Dict[str, Any]:
        """Get basic recommendations when AI is not available"""
        
        return {
            "suitable_roles": [
                {"role": "Junior Software Engineer", "match_score": 0.8, "reason": "Good foundation"},
                {"role": "Backend Developer", "match_score": 0.7, "reason": "With more experience"}
            ],
            "target_companies": [
                {"company": "Startups", "difficulty": "Easy", "preparation_weeks": 2},
                {"company": "Mid-level Companies", "difficulty": "Medium", "preparation_weeks": 4}
            ],
            "salary_range": {"min": 50000, "max": 100000, "currency": "USD"},
            "preparation_plan": "2-3 months of consistent practice",
            "next_steps": ["Build projects", "Practice coding problems"]
        }
    
    def _get_template_learning_plan(self, hours_per_week: int) -> Dict[str, Any]:
        """Get a template learning plan when AI is not available"""
        
        return {
            "week_1": {
                "monday": {"topic": "Arrays & Strings", "hours": min(hours_per_week / 7, 3), "resources": ["LeetCode Easy"]},
                "tuesday": {"topic": "Arrays & Strings Practice", "hours": min(hours_per_week / 7, 3), "resources": ["Solve 5 problems"]},
                "wednesday": {"topic": "Hash Maps", "hours": min(hours_per_week / 7, 3), "resources": ["Learn concept"]},
                "thursday": {"topic": "Hash Map Problems", "hours": min(hours_per_week / 7, 3), "resources": ["Solve 5 problems"]},
                "friday": {"topic": "Review", "hours": min(hours_per_week / 7, 2), "resources": ["Review weak areas"]},
                "saturday": {"topic": "Project Practice", "hours": min(hours_per_week / 7, 2), "resources": ["Build mini project"]},
                "sunday": {"topic": "Rest & Planning", "hours": 0, "resources": ["Plan next week"]}
            },
            "total_hours": hours_per_week,
            "checkpoints": ["Complete 20 easy problems by end of week 1"]
        }


# Initialize global service
ai_agent = AIAgentService()
