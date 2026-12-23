"""
Career Readiness Assessment Engine

Calculates role-based career readiness scores by combining LeetCode and GitHub analysis.
"""

import logging
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.models.career import CareerReadinessProfile, GitHubAnalysis, RoleRequirement
from app.models.coding import LeetCodeStatistics, LeetCodeTopicStats, LeetCodeAssessment

logger = logging.getLogger(__name__)


class CareerReadinessEngine:
    """Engine for calculating career readiness scores"""
    
    # Role definitions with requirements
    ROLE_DEFINITIONS = {
        "software-engineer": {
            "display_name": "Software Engineer",
            "required_languages": ["Python", "Java", "C++"],
            "preferred_languages": ["JavaScript", "Go"],
            "required_dsa_topics": ["Array", "String", "Tree", "Graph", "Dynamic Programming", "Hash Table"],
            "preferred_dsa_topics": ["Backtracking", "Trie", "Heap"],
            "min_repositories": 10,
            "min_commits": 100,
            "min_problems_solved": 150,
            "min_medium_problems": 50,
            "min_hard_problems": 10,
            "leetcode_weight": 0.5,
            "github_weight": 0.5
        },
        "python-developer": {
            "display_name": "Python Developer",
            "required_languages": ["Python"],
            "preferred_languages": ["JavaScript", "SQL"],
            "required_dsa_topics": ["Array", "String", "Hash Table", "Stack", "Queue"],
            "preferred_dsa_topics": ["Tree", "Graph"],
            "min_repositories": 5,
            "min_commits": 50,
            "min_problems_solved": 100,
            "min_medium_problems": 30,
            "min_hard_problems": 5,
            "leetcode_weight": 0.4,
            "github_weight": 0.6
        },
        "fullstack-developer": {
            "display_name": "Full Stack Developer",
            "required_languages": ["JavaScript", "TypeScript", "Python"],
            "preferred_languages": ["Java", "Go"],
            "required_dsa_topics": ["Array", "String", "Tree", "Hash Table"],
            "preferred_dsa_topics": ["Graph", "Dynamic Programming"],
            "min_repositories": 8,
            "min_commits": 80,
            "min_problems_solved": 120,
            "min_medium_problems": 40,
            "min_hard_problems": 5,
            "leetcode_weight": 0.4,
            "github_weight": 0.6
        },
        "backend-developer": {
            "display_name": "Backend Developer",
            "required_languages": ["Java", "Python", "Go"],
            "preferred_languages": ["C++", "Rust"],
            "required_dsa_topics": ["Array", "String", "Tree", "Graph", "Hash Table"],
            "preferred_dsa_topics": ["Dynamic Programming", "Heap"],
            "min_repositories": 6,
            "min_commits": 60,
            "min_problems_solved": 130,
            "min_medium_problems": 45,
            "min_hard_problems": 8,
            "leetcode_weight": 0.45,
            "github_weight": 0.55
        },
        "frontend-developer": {
            "display_name": "Frontend Developer",
            "required_languages": ["JavaScript", "TypeScript"],
            "preferred_languages": ["HTML", "CSS"],
            "required_dsa_topics": ["Array", "String", "Hash Table"],
            "preferred_dsa_topics": ["Tree", "Stack", "Queue"],
            "min_repositories": 5,
            "min_commits": 40,
            "min_problems_solved": 80,
            "min_medium_problems": 25,
            "min_hard_problems": 3,
            "leetcode_weight": 0.3,
            "github_weight": 0.7
        },
        "data-analyst": {
            "display_name": "Data Analyst",
            "required_languages": ["Python", "SQL", "R"],
            "preferred_languages": ["JavaScript"],
            "required_dsa_topics": ["Array", "Hash Table", "String"],
            "preferred_dsa_topics": ["Math", "Sorting"],
            "min_repositories": 3,
            "min_commits": 30,
            "min_problems_solved": 60,
            "min_medium_problems": 20,
            "min_hard_problems": 2,
            "leetcode_weight": 0.3,
            "github_weight": 0.7
        },
        "ml-engineer": {
            "display_name": "ML Engineer",
            "required_languages": ["Python"],
            "preferred_languages": ["R", "Julia", "C++"],
            "required_dsa_topics": ["Array", "Math", "Dynamic Programming"],
            "preferred_dsa_topics": ["Graph", "Tree"],
            "min_repositories": 4,
            "min_commits": 40,
            "min_problems_solved": 100,
            "min_medium_problems": 35,
            "min_hard_problems": 5,
            "leetcode_weight": 0.4,
            "github_weight": 0.6
        }
    }
    
    @staticmethod
    def get_role_requirements(role: str) -> Optional[Dict]:
        """Get requirements for a specific role"""
        return CareerReadinessEngine.ROLE_DEFINITIONS.get(role)
    
    @staticmethod
    def calculate_leetcode_readiness(
        db: Session,
        user_id: UUID,
        role_requirements: Dict
    ) -> Tuple[float, Dict]:
        """
        Calculate LeetCode readiness score for the role
        Returns: (score, details)
        """
        # Get LeetCode statistics
        statistics = db.query(LeetCodeStatistics).filter(
            LeetCodeStatistics.user_id == user_id
        ).first()
        
        if not statistics or statistics.total_solved == 0:
            return 0.0, {
                "error": "No LeetCode data found",
                "component_scores": {}
            }
        
        # Get topic statistics
        topics = db.query(LeetCodeTopicStats).filter(
            LeetCodeTopicStats.user_id == user_id
        ).all()
        
        topic_map = {topic.topic_name: topic for topic in topics}
        
        # Component 1: Total problems solved (20%)
        min_problems = role_requirements['min_problems_solved']
        problems_score = min(100, (statistics.total_solved / min_problems) * 100)
        
        # Component 2: Medium problems (30%)
        min_medium = role_requirements['min_medium_problems']
        medium_score = min(100, (statistics.medium_solved / min_medium) * 100)
        
        # Component 3: Hard problems (20%)
        min_hard = role_requirements['min_hard_problems']
        hard_score = min(100, (statistics.hard_solved / max(1, min_hard)) * 100)
        
        # Component 4: Required topic coverage (40%)
        required_topics = role_requirements['required_dsa_topics']
        covered_topics = 0
        topic_details = []
        
        for required_topic in required_topics:
            # Check if topic is covered (at least 5 problems)
            topic_covered = False
            for topic_name, topic_stats in topic_map.items():
                if required_topic.lower() in topic_name.lower():
                    if topic_stats.solved_count >= 5:
                        topic_covered = True
                        covered_topics += 1
                        topic_details.append({
                            "name": required_topic,
                            "status": "covered",
                            "solved": topic_stats.solved_count
                        })
                    else:
                        topic_details.append({
                            "name": required_topic,
                            "status": "weak",
                            "solved": topic_stats.solved_count
                        })
                    break
            
            if not topic_covered and required_topic not in [t['name'] for t in topic_details]:
                topic_details.append({
                    "name": required_topic,
                    "status": "missing",
                    "solved": 0
                })
        
        topic_coverage_score = (covered_topics / len(required_topics)) * 100 if required_topics else 100
        
        # Calculate weighted score
        leetcode_score = (
            problems_score * 0.20 +
            medium_score * 0.30 +
            hard_score * 0.20 +
            topic_coverage_score * 0.30
        )
        
        details = {
            "component_scores": {
                "total_problems": round(problems_score, 2),
                "medium_problems": round(medium_score, 2),
                "hard_problems": round(hard_score, 2),
                "topic_coverage": round(topic_coverage_score, 2)
            },
            "statistics": {
                "total_solved": statistics.total_solved,
                "easy_solved": statistics.easy_solved,
                "medium_solved": statistics.medium_solved,
                "hard_solved": statistics.hard_solved
            },
            "topic_details": topic_details,
            "covered_topics": covered_topics,
            "total_required_topics": len(required_topics)
        }
        
        return round(leetcode_score, 2), details
    
    @staticmethod
    def calculate_github_readiness(
        db: Session,
        user_id: UUID,
        role_requirements: Dict
    ) -> Tuple[float, Dict]:
        """
        Calculate GitHub readiness score for the role
        Returns: (score, details)
        """
        # Get GitHub analysis
        github_analysis = db.query(GitHubAnalysis).filter(
            GitHubAnalysis.user_id == user_id
        ).order_by(GitHubAnalysis.created_at.desc()).first()
        
        if not github_analysis:
            return 0.0, {
                "error": "No GitHub profile connected",
                "component_scores": {}
            }
        
        # Component 1: Language relevance (40%)
        required_langs = role_requirements['required_languages']
        preferred_langs = role_requirements.get('preferred_languages', [])
        
        lang_dist = github_analysis.language_distribution or {}
        
        # Calculate language score
        required_lang_coverage = 0
        preferred_lang_coverage = 0
        matched_languages = []
        missing_languages = []
        
        for lang in required_langs:
            if any(lang.lower() in key.lower() for key in lang_dist.keys()):
                required_lang_coverage += 1
                matched_key = next(key for key in lang_dist.keys() if lang.lower() in key.lower())
                matched_languages.append({
                    "name": lang,
                    "percentage": lang_dist[matched_key],
                    "status": "present"
                })
            else:
                missing_languages.append(lang)
        
        for lang in preferred_langs:
            if any(lang.lower() in key.lower() for key in lang_dist.keys()):
                preferred_lang_coverage += 1
        
        language_score = (
            (required_lang_coverage / len(required_langs)) * 80 +
            (preferred_lang_coverage / max(1, len(preferred_langs))) * 20
        ) if required_langs else 0
        
        # Component 2: Repository count and quality (30%)
        min_repos = role_requirements['min_repositories']
        repo_count_score = min(100, (github_analysis.original_repos / min_repos) * 100)
        
        # Component 3: Documentation quality (10%)
        doc_score = github_analysis.documentation_score or 0
        
        # Component 4: Activity and consistency (20%)
        activity_score = 0
        if github_analysis.is_active:
            activity_score += 50  # Active in last 30 days
        
        # Account age bonus
        if github_analysis.account_age_days:
            if github_analysis.account_age_days >= 365:
                activity_score += 50
            else:
                activity_score += (github_analysis.account_age_days / 365) * 50
        
        # Calculate weighted score
        github_score = (
            language_score * 0.40 +
            repo_count_score * 0.30 +
            doc_score * 0.10 +
            activity_score * 0.20
        )
        
        details = {
            "component_scores": {
                "language_relevance": round(language_score, 2),
                "repository_count": round(repo_count_score, 2),
                "documentation_quality": round(doc_score, 2),
                "activity_consistency": round(activity_score, 2)
            },
            "statistics": {
                "total_repos": github_analysis.public_repos,
                "original_repos": github_analysis.original_repos,
                "total_stars": github_analysis.total_stars,
                "is_active": github_analysis.is_active
            },
            "language_analysis": {
                "distribution": lang_dist,
                "matched_languages": matched_languages,
                "missing_languages": missing_languages,
                "primary_language": github_analysis.primary_language
            }
        }
        
        return round(github_score, 2), details
    
    @staticmethod
    def calculate_overall_readiness(
        db: Session,
        user_id: UUID,
        dream_role: str
    ) -> Dict:
        """
        Calculate overall career readiness combining LeetCode and GitHub
        """
        # Get role requirements
        role_requirements = CareerReadinessEngine.get_role_requirements(dream_role)
        
        if not role_requirements:
            return {
                "success": False,
                "error": f"Unknown role: {dream_role}"
            }
        
        # Calculate LeetCode readiness
        leetcode_score, leetcode_details = CareerReadinessEngine.calculate_leetcode_readiness(
            db, user_id, role_requirements
        )
        
        # Calculate GitHub readiness
        github_score, github_details = CareerReadinessEngine.calculate_github_readiness(
            db, user_id, role_requirements
        )
        
        # Calculate overall score with weights
        leetcode_weight = role_requirements['leetcode_weight']
        github_weight = role_requirements['github_weight']
        
        overall_score = (
            leetcode_score * leetcode_weight +
            github_score * github_weight
        )
        
        # Determine readiness level
        if overall_score >= 80:
            readiness_level = "well_prepared"
        elif overall_score >= 60:
            readiness_level = "ready"
        elif overall_score >= 40:
            readiness_level = "partially_ready"
        else:
            readiness_level = "not_ready"
        
        # Update or create profile
        profile = db.query(CareerReadinessProfile).filter(
            CareerReadinessProfile.user_id == user_id
        ).first()
        
        if not profile:
            profile = CareerReadinessProfile(user_id=user_id)
            db.add(profile)
        
        profile.dream_role = dream_role
        profile.overall_readiness_score = round(overall_score, 2)
        profile.leetcode_readiness_score = leetcode_score
        profile.github_readiness_score = github_score
        profile.readiness_level = readiness_level
        profile.last_analyzed_at = datetime.utcnow()
        profile.analysis_count = (profile.analysis_count or 0) + 1
        
        db.commit()
        db.refresh(profile)
        
        return {
            "success": True,
            "profile": profile,
            "overall_score": round(overall_score, 2),
            "leetcode_score": leetcode_score,
            "github_score": github_score,
            "readiness_level": readiness_level,
            "role_display_name": role_requirements['display_name'],
            "details": {
                "leetcode": leetcode_details,
                "github": github_details,
                "weights": {
                    "leetcode_weight": leetcode_weight,
                    "github_weight": github_weight
                }
            }
        }
    
    @staticmethod
    def get_available_roles() -> List[Dict]:
        """Get list of available roles"""
        return [
            {
                "value": role_key,
                "label": role_data['display_name'],
                "description": f"Focus: {', '.join(role_data['required_languages'][:3])}"
            }
            for role_key, role_data in CareerReadinessEngine.ROLE_DEFINITIONS.items()
        ]
