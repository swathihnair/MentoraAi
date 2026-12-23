"""
Improvement Roadmap Generator

Generates personalized improvement roadmaps based on gap analysis.
"""

import logging
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.models.career import ImprovementRoadmap, CareerReadinessProfile, GitHubAnalysis
from app.models.coding import LeetCodeStatistics, LeetCodeTopicStats
from app.services.career_readiness_engine import CareerReadinessEngine

logger = logging.getLogger(__name__)


class ImprovementRoadmapGenerator:
    """Generator for personalized improvement roadmaps"""
    
    @staticmethod
    def generate_roadmap(
        db: Session,
        user_id: UUID,
        readiness_analysis: Dict
    ) -> Dict:
        """
        Generate personalized improvement roadmap based on gap analysis
        """
        # Get career readiness profile
        profile = db.query(CareerReadinessProfile).filter(
            CareerReadinessProfile.user_id == user_id
        ).first()
        
        if not profile:
            return {
                "success": False,
                "error": "No career readiness analysis found. Please run analysis first."
            }
        
        dream_role = profile.dream_role
        role_requirements = CareerReadinessEngine.get_role_requirements(dream_role)
        
        if not role_requirements:
            return {
                "success": False,
                "error": f"Unknown role: {dream_role}"
            }
        
        # Extract details from analysis
        leetcode_details = readiness_analysis['details']['leetcode']
        github_details = readiness_analysis['details']['github']
        
        # Identify skill gaps
        skill_gaps = ImprovementRoadmapGenerator._identify_skill_gaps(
            leetcode_details,
            github_details,
            role_requirements
        )
        
        # Identify strengths
        strengths = ImprovementRoadmapGenerator._identify_strengths(
            leetcode_details,
            github_details
        )
        
        # Generate prioritized actions
        immediate_actions = ImprovementRoadmapGenerator._generate_immediate_actions(
            skill_gaps,
            profile.overall_readiness_score
        )
        
        short_term_actions = ImprovementRoadmapGenerator._generate_short_term_actions(
            skill_gaps,
            role_requirements
        )
        
        long_term_actions = ImprovementRoadmapGenerator._generate_long_term_actions(
            skill_gaps,
            role_requirements
        )
        
        # Generate overall summary
        overall_summary = ImprovementRoadmapGenerator._generate_summary(
            profile,
            skill_gaps,
            role_requirements
        )
        
        # Calculate timeline
        estimated_weeks = ImprovementRoadmapGenerator._estimate_timeline(
            skill_gaps,
            profile.overall_readiness_score
        )
        
        # Create or update roadmap
        roadmap = db.query(ImprovementRoadmap).filter(
            ImprovementRoadmap.user_id == user_id,
            ImprovementRoadmap.is_active == True
        ).first()
        
        if not roadmap:
            roadmap = ImprovementRoadmap(user_id=user_id)
            db.add(roadmap)
        
        roadmap.target_role = dream_role
        roadmap.current_readiness_score = profile.overall_readiness_score
        roadmap.target_readiness_score = 80.0
        
        roadmap.skill_gaps = skill_gaps['all_gaps']
        roadmap.strength_areas = strengths
        
        roadmap.missing_languages = skill_gaps['missing_languages']
        roadmap.weak_languages = skill_gaps['weak_languages']
        roadmap.weak_dsa_topics = skill_gaps['weak_dsa_topics']
        roadmap.missing_dsa_topics = skill_gaps['missing_dsa_topics']
        roadmap.github_recommendations = skill_gaps['github_recommendations']
        
        roadmap.immediate_actions = immediate_actions
        roadmap.short_term_actions = short_term_actions
        roadmap.long_term_actions = long_term_actions
        
        roadmap.overall_summary = overall_summary
        roadmap.estimated_weeks = estimated_weeks
        roadmap.weekly_hours_required = 10.0  # Recommended 10 hours per week
        
        roadmap.is_active = True
        
        db.commit()
        db.refresh(roadmap)
        
        return {
            "success": True,
            "roadmap": roadmap
        }
    
    @staticmethod
    def _identify_skill_gaps(
        leetcode_details: Dict,
        github_details: Dict,
        role_requirements: Dict
    ) -> Dict:
        """Identify all skill gaps"""
        gaps = {
            "missing_languages": [],
            "weak_languages": [],
            "missing_dsa_topics": [],
            "weak_dsa_topics": [],
            "github_recommendations": [],
            "all_gaps": []
        }
        
        # Language gaps
        if 'language_analysis' in github_details:
            lang_analysis = github_details['language_analysis']
            gaps['missing_languages'] = lang_analysis.get('missing_languages', [])
            
            # Check for weak languages (< 10% usage)
            for matched in lang_analysis.get('matched_languages', []):
                if matched['percentage'] < 10:
                    gaps['weak_languages'].append({
                        "name": matched['name'],
                        "current_percentage": matched['percentage']
                    })
        
        # DSA topic gaps
        if 'topic_details' in leetcode_details:
            for topic in leetcode_details['topic_details']:
                if topic['status'] == 'missing':
                    gaps['missing_dsa_topics'].append(topic['name'])
                elif topic['status'] == 'weak':
                    gaps['weak_dsa_topics'].append({
                        "name": topic['name'],
                        "solved": topic['solved']
                    })
        
        # GitHub improvements
        if 'statistics' in github_details:
            stats = github_details['statistics']
            
            if stats['original_repos'] < role_requirements['min_repositories']:
                gaps['github_recommendations'].append({
                    "type": "repositories",
                    "message": f"Build more projects. Target: {role_requirements['min_repositories']} repos, Current: {stats['original_repos']}"
                })
            
            if not stats['is_active']:
                gaps['github_recommendations'].append({
                    "type": "activity",
                    "message": "Increase coding activity. Commit regularly (aim for 3-5 commits per week)"
                })
        
        # Compile all gaps for summary
        gaps['all_gaps'] = (
            [{"type": "language", "item": lang} for lang in gaps['missing_languages']] +
            [{"type": "weak_language", "item": lang['name']} for lang in gaps['weak_languages']] +
            [{"type": "dsa_topic", "item": topic} for topic in gaps['missing_dsa_topics']] +
            [{"type": "weak_dsa", "item": topic['name']} for topic in gaps['weak_dsa_topics']]
        )
        
        return gaps
    
    @staticmethod
    def _identify_strengths(
        leetcode_details: Dict,
        github_details: Dict
    ) -> List[Dict]:
        """Identify strength areas"""
        strengths = []
        
        # LeetCode strengths
        if 'topic_details' in leetcode_details:
            covered_topics = [
                topic for topic in leetcode_details['topic_details']
                if topic['status'] == 'covered' and topic['solved'] >= 10
            ]
            
            if covered_topics:
                strengths.append({
                    "category": "DSA Topics",
                    "details": f"Strong in {len(covered_topics)} topics: {', '.join([t['name'] for t in covered_topics[:3]])}"
                })
        
        # GitHub strengths
        if 'language_analysis' in github_details:
            lang_analysis = github_details['language_analysis']
            primary = lang_analysis.get('primary_language')
            
            if primary:
                strengths.append({
                    "category": "Programming Languages",
                    "details": f"Primary language: {primary}"
                })
            
            matched_langs = lang_analysis.get('matched_languages', [])
            strong_langs = [l for l in matched_langs if l['percentage'] >= 20]
            
            if strong_langs:
                strengths.append({
                    "category": "Language Proficiency",
                    "details": f"Strong proficiency in: {', '.join([l['name'] for l in strong_langs])}"
                })
        
        return strengths
    
    @staticmethod
    def _generate_immediate_actions(skill_gaps: Dict, current_score: float) -> List[Dict]:
        """Generate immediate actions (Week 1-2)"""
        actions = []
        
        # Priority 1: Missing critical languages
        if skill_gaps['missing_languages']:
            primary_missing = skill_gaps['missing_languages'][0]
            actions.append({
                "priority": "critical",
                "action": f"Start learning {primary_missing}",
                "description": f"Complete basic {primary_missing} tutorial and build a simple project",
                "estimated_hours": 15,
                "resources": [
                    f"Official {primary_missing} documentation",
                    f"{primary_missing} crash course on YouTube",
                    f"Build a mini-project in {primary_missing}"
                ]
            })
        
        # Priority 2: Missing DSA topics
        if skill_gaps['missing_dsa_topics']:
            top_missing = skill_gaps['missing_dsa_topics'][:2]
            actions.append({
                "priority": "high",
                "action": f"Master {' and '.join(top_missing)} concepts",
                "description": "Learn theory and solve 10 problems in each topic",
                "estimated_hours": 12,
                "resources": [
                    "LeetCode topic-specific practice",
                    "Watch video tutorials on the topics",
                    "Solve easy and medium problems"
                ]
            })
        
        # Priority 3: Increase activity if score is low
        if current_score < 50:
            actions.append({
                "priority": "high",
                "action": "Establish daily coding routine",
                "description": "Solve 2 problems daily and make at least 1 GitHub commit",
                "estimated_hours": 10,
                "resources": [
                    "Set daily reminders",
                    "Join coding challenge groups",
                    "Track progress weekly"
                ]
            })
        
        return actions
    
    @staticmethod
    def _generate_short_term_actions(skill_gaps: Dict, role_requirements: Dict) -> List[Dict]:
        """Generate short-term actions (Week 3-6)"""
        actions = []
        
        # Strengthen weak topics
        if skill_gaps['weak_dsa_topics']:
            actions.append({
                "priority": "medium",
                "action": "Strengthen weak DSA topics",
                "description": f"Practice {len(skill_gaps['weak_dsa_topics'])} weak topics until proficient",
                "estimated_hours": 20,
                "topics": [topic['name'] for topic in skill_gaps['weak_dsa_topics']],
                "resources": [
                    "Solve 15-20 problems per topic",
                    "Focus on medium difficulty",
                    "Review solutions and patterns"
                ]
            })
        
        # Build projects
        if skill_gaps['github_recommendations']:
            actions.append({
                "priority": "medium",
                "action": "Build portfolio projects",
                "description": f"Create 2-3 projects using {', '.join(role_requirements['required_languages'][:2])}",
                "estimated_hours": 25,
                "resources": [
                    "Choose project ideas relevant to target role",
                    "Write comprehensive README files",
                    "Deploy projects online"
                ]
            })
        
        # Improve weak languages
        if skill_gaps['weak_languages']:
            actions.append({
                "priority": "medium",
                "action": "Strengthen language proficiency",
                "description": f"Build projects in {skill_gaps['weak_languages'][0]['name']}",
                "estimated_hours": 15,
                "resources": [
                    "Complete intermediate tutorials",
                    "Contribute to open source projects",
                    "Build 1-2 medium-sized projects"
                ]
            })
        
        return actions
    
    @staticmethod
    def _generate_long_term_actions(skill_gaps: Dict, role_requirements: Dict) -> List[Dict]:
        """Generate long-term actions (Week 7+)"""
        actions = []
        
        # Advanced topics
        if role_requirements.get('preferred_dsa_topics'):
            actions.append({
                "priority": "low",
                "action": "Master advanced DSA topics",
                "description": f"Learn {', '.join(role_requirements['preferred_dsa_topics'][:3])}",
                "estimated_hours": 30,
                "resources": [
                    "Advanced algorithms courses",
                    "Solve hard problems",
                    "Study competitive programming"
                ]
            })
        
        # Preferred languages
        if role_requirements.get('preferred_languages'):
            actions.append({
                "priority": "low",
                "action": "Learn additional languages",
                "description": f"Gain proficiency in {', '.join(role_requirements['preferred_languages'][:2])}",
                "estimated_hours": 25,
                "resources": [
                    "Online courses",
                    "Build projects",
                    "Read documentation"
                ]
            })
        
        # System design and architecture
        actions.append({
            "priority": "low",
            "action": "Learn system design",
            "description": "Study system design patterns and architecture",
            "estimated_hours": 20,
            "resources": [
                "System Design courses",
                "Read engineering blogs",
                "Design popular systems"
            ]
        })
        
        return actions
    
    @staticmethod
    def _generate_summary(
        profile: CareerReadinessProfile,
        skill_gaps: Dict,
        role_requirements: Dict
    ) -> str:
        """Generate overall roadmap summary"""
        score = profile.overall_readiness_score
        role = role_requirements['display_name']
        
        summary = f"""
Career Readiness Improvement Plan for {role}

Current Status: {profile.readiness_level.replace('_', ' ').title()} ({score:.1f}/100)

You're on the path to becoming job-ready for {role} positions. Here's what needs focus:

Gap Analysis:
- Missing Languages: {len(skill_gaps['missing_languages'])} language(s) to learn
- Weak Languages: {len(skill_gaps['weak_languages'])} language(s) to strengthen
- Missing DSA Topics: {len(skill_gaps['missing_dsa_topics'])} topic(s) to cover
- Weak DSA Topics: {len(skill_gaps['weak_dsa_topics'])} topic(s) to improve

Your improvement plan is organized into three phases:
1. Immediate Actions (Weeks 1-2): Critical skills and foundations
2. Short-term Actions (Weeks 3-6): Building proficiency and projects
3. Long-term Actions (Weeks 7+): Advanced skills and optimization

Follow this roadmap consistently, and you'll significantly improve your readiness score.
Remember: Consistent daily practice is more important than intensity.
        """.strip()
        
        return summary
    
    @staticmethod
    def _estimate_timeline(skill_gaps: Dict, current_score: float) -> int:
        """Estimate weeks needed for improvement"""
        # Base timeline
        if current_score >= 70:
            base_weeks = 4
        elif current_score >= 50:
            base_weeks = 8
        elif current_score >= 30:
            base_weeks = 12
        else:
            base_weeks = 16
        
        # Add time for gaps
        gap_count = len(skill_gaps['all_gaps'])
        additional_weeks = min(8, gap_count // 2)
        
        return base_weeks + additional_weeks
    
    @staticmethod
    def get_roadmap(db: Session, user_id: UUID) -> Optional[ImprovementRoadmap]:
        """Get active roadmap for user"""
        return db.query(ImprovementRoadmap).filter(
            ImprovementRoadmap.user_id == user_id,
            ImprovementRoadmap.is_active == True
        ).order_by(ImprovementRoadmap.created_at.desc()).first()
