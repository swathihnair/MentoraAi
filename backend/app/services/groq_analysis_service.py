"""
Groq AI-powered Analysis Service
Provides deep LeetCode profile analysis and personalized study plans
"""

import os
import json
import logging
from typing import Dict, List, Optional
import httpx

logger = logging.getLogger(__name__)

class GroqAnalysisService:
    """Service for analyzing LeetCode profiles and generating study plans using Groq API"""
    
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    MODEL = "mixtral-8x7b-32768"
    
    @staticmethod
    async def analyze_profile(profile_data: Dict, completed_problems: Optional[List[int]] = None) -> Dict:
        """
        Deep analysis of LeetCode profile using Groq
        
        Args:
            profile_data: LeetCode profile stats
            completed_problems: List of problem IDs already solved (to exclude from roadmap)
            
        Returns:
            Detailed analysis with weak areas, strengths, and recommendations
        """
        try:
            if not GroqAnalysisService.GROQ_API_KEY:
                logger.warning("Groq API key not configured")
                return GroqAnalysisService._fallback_analysis(profile_data)
            
            analysis_prompt = f"""Generate an evidence-only coding assessment from the following structured analytics.
Do not invent problems solved, topic mastery, contest results, percentages, or achievements.
Use "Insufficient evidence" when the evidence is absent.

Analytics JSON:
{json.dumps(profile_data, ensure_ascii=True)}

Respond ONLY with valid JSON in this format:
{{
  "overall_summary": "2-4 sentence summary based only on the analytics",
  "coding_level": "Beginner/Intermediate/Advanced/Expert/Not assessed",
  "placement_readiness": "Not ready/Partially ready/Ready/Well prepared/Insufficient evidence",
  "strengths": [{{"topic": "topic", "reason": "evidence-based reason"}}],
  "weaknesses": [{{"topic": "topic", "reason": "evidence-based reason"}}],
  "recommendations": ["specific evidence-based next step"],
  "difficulty_balance_score": 0,
  "topic_coverage_score": 0
}}"""
            
            response = await GroqAnalysisService._call_groq_api(analysis_prompt)
            analysis = json.loads(response)
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing profile with Groq: {str(e)}")
            return GroqAnalysisService._fallback_analysis(profile_data)
    
    @staticmethod
    async def generate_study_plan(
        profile_data: Dict, 
        dream_role: str,
        completed_problems: Optional[List[int]] = None,
        days_available: int = 60
    ) -> Dict:
        """
        Generate personalized day-by-day study plan using Groq
        
        Args:
            profile_data: LeetCode profile stats
            dream_role: Target career role (e.g., "Software Engineer", "Data Scientist")
            completed_problems: List of problem IDs already solved
            days_available: Number of days to reach goal
            
        Returns:
            Detailed day-by-day study plan
        """
        try:
            if not GroqAnalysisService.GROQ_API_KEY:
                logger.warning("Groq API key not configured")
                return GroqAnalysisService._fallback_study_plan(profile_data, dream_role, days_available)
            
            completed_note = f"Already completed {len(completed_problems or [])} problems. DO NOT suggest these in the plan." if completed_problems else "No completed problems to exclude."
            
            plan_prompt = f"""Create a detailed {days_available}-day LeetCode study plan to achieve the goal: {dream_role}

Current Profile:
- Problems Solved: {profile_data.get('total_solved', 0)}
- Easy/Medium/Hard: {profile_data.get('easy_solved', 0)}/{profile_data.get('medium_solved', 0)}/{profile_data.get('hard_solved', 0)}
- Acceptance Rate: {profile_data.get('acceptance_rate', 0):.2f}%

{completed_note}

Create a JSON plan with:
1. 4 phases (each phase description, focus topics, number of days)
2. For EACH DAY (1-{days_available}):
   - Day number
   - Topics to study
   - Problem types to practice (Easy/Medium/Hard)
   - Number of problems to solve
   - Focus areas for that day
   - Expected time commitment (hours)

Format:
{{
  "goal": "Description of goal",
  "total_days": {days_available},
  "phases": [
    {{
      "phase": 1,
      "name": "Phase Name",
      "duration_days": <number>,
      "focus": "What this phase focuses on",
      "topics": ["topic1", "topic2"],
      "difficulty_distribution": {{"easy": X, "medium": Y, "hard": Z}}
    }}
  ],
  "daily_plan": [
    {{
      "day": 1,
      "topics": ["Topic1", "Topic2"],
      "problems_target": {{
        "easy": 1,
        "medium": 1,
        "hard": 0
      }},
      "problem_categories": ["Category1", "Category2"],
      "focus_areas": ["Specific area to practice"],
      "expected_hours": 2,
      "tips": "Specific tips for this day"
    }}
  ],
  "weekly_milestones": [
    {{
      "week": 1,
      "goal": "What to achieve",
      "total_problems": <number>
    }}
  ]
}}

Respond ONLY with valid JSON, no additional text."""
            
            response = await GroqAnalysisService._call_groq_api(plan_prompt, temperature=0.7)
            plan = json.loads(response)
            return plan
            
        except Exception as e:
            logger.error(f"Error generating study plan with Groq: {str(e)}")
            return GroqAnalysisService._fallback_study_plan(profile_data, dream_role, days_available)
    
    @staticmethod
    async def analyze_strengths_weaknesses(profile_data: Dict) -> Dict:
        """
        Detailed analysis of coding strengths and weaknesses
        
        Args:
            profile_data: LeetCode profile data
            
        Returns:
            Detailed strengths/weaknesses analysis
        """
        try:
            if not GroqAnalysisService.GROQ_API_KEY:
                return {"error": "Groq API not configured"}
            
            prompt = f"""Based on this LeetCode profile, analyze strengths and weaknesses:

Profile:
- Total Solved: {profile_data.get('total_solved', 0)}
- Easy: {profile_data.get('easy_solved', 0)} | Medium: {profile_data.get('medium_solved', 0)} | Hard: {profile_data.get('hard_solved', 0)}
- Acceptance Rate: {profile_data.get('acceptance_rate', 0):.2f}%

Provide JSON:
{{
  "strengths": ["strength1", "strength2", ...],
  "weaknesses": ["weakness1", "weakness2", ...],
  "patterns": "Describe patterns in coding behavior",
  "improvement_areas": ["area1", "area2"],
  "quick_wins": ["What to focus on for quick improvement"]
}}

Respond ONLY with JSON, no additional text."""
            
            response = await GroqAnalysisService._call_groq_api(prompt)
            return json.loads(response)
            
        except Exception as e:
            logger.error(f"Error analyzing strengths/weaknesses: {str(e)}")
            return {"error": str(e)}
    
    @staticmethod
    async def _call_groq_api(prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """
        Call Groq API
        
        Args:
            prompt: Prompt to send
            temperature: Temperature for response (lower = more deterministic)
            max_tokens: Max tokens to generate
            
        Returns:
            API response text
        """
        try:
            headers = {
                "Authorization": f"Bearer {GroqAnalysisService.GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": GroqAnalysisService.MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    GroqAnalysisService.GROQ_API_URL,
                    headers=headers,
                    json=payload
                )
                
                if response.status_code != 200:
                    logger.error(f"Groq API error: {response.status_code} - {response.text}")
                    raise Exception(f"Groq API returned {response.status_code}")
                
                result = response.json()
                return result["choices"][0]["message"]["content"]
        
        except Exception as e:
            logger.error(f"Groq API call failed: {str(e)}")
            raise
    
    @staticmethod
    def _fallback_analysis(profile_data: Dict) -> Dict:
        """Fallback analysis when Groq is unavailable"""
        profile = profile_data.get("profile", profile_data)
        total_solved = profile.get("total_solved")
        strong = profile_data.get("strong_topics", [])
        weak = profile_data.get("weak_topics", [])
        moderate = profile_data.get("moderate_topics", [])
        distribution = profile_data.get("difficulty_distribution", {})
        consistency = profile_data.get("consistency", {})
        if total_solved is None:
            coding_level = "Not assessed"
        elif total_solved < 50:
            coding_level = "Beginner"
        elif total_solved < 150:
            coding_level = "Intermediate"
        elif total_solved < 400:
            coding_level = "Advanced"
        else:
            coding_level = "Expert"

        summary_parts = []
        if total_solved is not None:
            summary_parts.append(f"The available public profile reports {total_solved} problems solved.")
        if strong:
            summary_parts.append(f"Verified strong topic evidence: {', '.join(strong)}.")
        if weak:
            summary_parts.append(f"Topic areas with limited verified evidence: {', '.join(weak)}.")
        if consistency.get("score") is not None:
            summary_parts.append(f"Submission calendar evidence indicates a consistency score of {consistency['score']}.")
        if not summary_parts:
            summary_parts.append("There is insufficient public data for a reliable coding assessment.")

        return {
            "overall_summary": " ".join(summary_parts),
            "coding_level": coding_level,
            "placement_readiness": "Insufficient evidence" if not strong else "Partially ready",
            "strengths": [
                {"topic": topic, "reason": "Verified topic evidence is strong."}
                for topic in strong
            ],
            "weaknesses": [
                {"topic": topic, "reason": "Verified topic evidence is limited."}
                for topic in weak
            ],
            "recommendations": [
                f"Continue focused practice in {topic}."
                for topic in (weak or moderate)
            ],
            "difficulty_balance_score": distribution.get("medium_percentage"),
            "topic_coverage_score": len(strong) + len(moderate),
        }
    
    @staticmethod
    def _fallback_study_plan(profile_data: Dict, dream_role: str, days: int) -> Dict:
        """Fallback study plan when Groq is unavailable"""
        return {
            "goal": f"Achieve {dream_role} role",
            "total_days": days,
            "phases": [
                {
                    "phase": 1,
                    "name": "Foundation Building",
                    "duration_days": days // 4,
                    "focus": "Master basic algorithms",
                    "topics": ["Arrays", "Strings", "Sorting"],
                    "difficulty_distribution": {"easy": 60, "medium": 40, "hard": 0}
                },
                {
                    "phase": 2,
                    "name": "Intermediate Concepts",
                    "duration_days": days // 4,
                    "focus": "Learn core DSA",
                    "topics": ["Trees", "Graphs", "Hashing"],
                    "difficulty_distribution": {"easy": 20, "medium": 60, "hard": 20}
                },
                {
                    "phase": 3,
                    "name": "Advanced Topics",
                    "duration_days": days // 4,
                    "focus": "Master complex algorithms",
                    "topics": ["DP", "Backtracking", "Greedy"],
                    "difficulty_distribution": {"easy": 10, "medium": 40, "hard": 50}
                },
                {
                    "phase": 4,
                    "name": "Interview Preparation",
                    "duration_days": days // 4,
                    "focus": "Practice interview patterns",
                    "topics": ["System Design", "Mock Interviews"],
                    "difficulty_distribution": {"easy": 0, "medium": 30, "hard": 70}
                }
            ],
            "daily_plan": [
                {
                    "day": i,
                    "topics": ["Arrays", "Strings"][:((i % 3) + 1)],
                    "problems_target": {"easy": 2, "medium": 1, "hard": 0},
                    "problem_categories": ["Array Manipulation", "String Processing"],
                    "focus_areas": ["Time complexity", "Space optimization"],
                    "expected_hours": 2,
                    "tips": "Start with easy problems to warm up"
                }
                for i in range(1, min(days + 1, 61))
            ],
            "weekly_milestones": [
                {
                    "week": w,
                    "goal": f"Complete week {w} focus areas",
                    "total_problems": 20
                }
                for w in range(1, (days // 7) + 2)
            ]
        }
