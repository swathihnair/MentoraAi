"""
LeetCode Analytics and Skill Assessment Service

Analyzes coding performance and generates skill assessments.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from uuid import UUID

from app.models.coding import (
    LeetCodeStatistics, LeetCodeTopicStats,
    LeetCodeSubmission, LeetCodeAssessment
)

logger = logging.getLogger(__name__)


class LeetCodeAnalytics:
    """Analytics engine for LeetCode performance assessment"""
    
    # Thresholds for assessment
    STRONG_THRESHOLD = 10  # 10+ problems in a topic
    MODERATE_THRESHOLD = 5  # 5-9 problems
    WEAK_THRESHOLD = 2     # 2-4 problems
    
    # Difficulty weights for scoring
    DIFFICULTY_WEIGHTS = {
        'easy': 1,
        'medium': 3,
        'hard': 5
    }
    
    @staticmethod
    def calculate_topic_assessment(topic_stats: LeetCodeTopicStats) -> Dict:
        """Assess skill level for a single topic"""
        
        solved = topic_stats.solved_count
        easy = topic_stats.easy_count
        medium = topic_stats.medium_count
        hard = topic_stats.hard_count
        
        # Calculate weighted score
        weighted_score = (
            easy * LeetCodeAnalytics.DIFFICULTY_WEIGHTS['easy'] +
            medium * LeetCodeAnalytics.DIFFICULTY_WEIGHTS['medium'] +
            hard * LeetCodeAnalytics.DIFFICULTY_WEIGHTS['hard']
        )
        
        # Determine assessment status
        if solved >= LeetCodeAnalytics.STRONG_THRESHOLD and weighted_score >= 30:
            status = "strong"
            reason = f"Solved {solved} problems including {hard} hard problems. Strong understanding demonstrated."
        elif solved >= LeetCodeAnalytics.STRONG_THRESHOLD:
            status = "strong"
            reason = f"Solved {solved} problems with consistent practice across difficulty levels."
        elif solved >= LeetCodeAnalytics.MODERATE_THRESHOLD:
            status = "moderate"
            reason = f"Solved {solved} problems. Moderate understanding, needs more practice on harder problems."
        elif solved >= LeetCodeAnalytics.WEAK_THRESHOLD:
            status = "weak"
            reason = f"Limited practice with only {solved} problems solved. Needs significant improvement."
        else:
            status = "not_assessed"
            reason = "Insufficient data to assess this topic."
        
        return {
            "status": status,
            "reason": reason,
            "solved_count": solved,
            "weighted_score": weighted_score,
            "difficulty_distribution": {
                "easy": easy,
                "medium": medium,
                "hard": hard
            }
        }
    
    @staticmethod
    def assess_all_topics(db: Session, user_id: UUID) -> Dict:
        """Assess all topics and categorize them"""
        
        topics = db.query(LeetCodeTopicStats).filter(
            LeetCodeTopicStats.user_id == user_id
        ).all()
        
        strong_topics = []
        moderate_topics = []
        weak_topics = []
        not_assessed_topics = []
        
        for topic in topics:
            assessment = LeetCodeAnalytics.calculate_topic_assessment(topic)
            
            topic_data = {
                "name": topic.topic_name,
                "solved": assessment['solved_count'],
                "weighted_score": assessment['weighted_score'],
                "distribution": assessment['difficulty_distribution'],
                "reason": assessment['reason']
            }
            
            # Update topic assessment in database
            topic.assessment_status = assessment['status']
            topic.assessment_reason = assessment['reason']
            
            # Categorize
            if assessment['status'] == 'strong':
                strong_topics.append(topic_data)
            elif assessment['status'] == 'moderate':
                moderate_topics.append(topic_data)
            elif assessment['status'] == 'weak':
                weak_topics.append(topic_data)
            else:
                not_assessed_topics.append(topic_data)
        
        db.commit()
        
        return {
            "strong": sorted(strong_topics, key=lambda x: x['weighted_score'], reverse=True),
            "moderate": sorted(moderate_topics, key=lambda x: x['weighted_score'], reverse=True),
            "weak": sorted(weak_topics, key=lambda x: x['solved'], reverse=True),
            "not_assessed": not_assessed_topics
        }
    
    @staticmethod
    def calculate_consistency_score(db: Session, user_id: UUID) -> float:
        """Calculate coding consistency based on submission patterns"""
        
        # Get submissions from last 60 days
        sixty_days_ago = datetime.utcnow() - timedelta(days=60)
        
        submissions = db.query(LeetCodeSubmission).filter(
            LeetCodeSubmission.user_id == user_id,
            LeetCodeSubmission.submitted_at >= sixty_days_ago
        ).all()
        
        if not submissions:
            return 0.0
        
        # Count active days
        submission_dates = set()
        for sub in submissions:
            if sub.submitted_at:
                submission_dates.add(sub.submitted_at.date())
        
        active_days = len(submission_dates)
        
        # Calculate consistency (0-100 scale)
        # 30+ active days in 60 days = 100%
        consistency = min(100.0, (active_days / 30) * 100)
        
        return round(consistency, 2)
    
    @staticmethod
    def calculate_difficulty_balance(statistics: LeetCodeStatistics) -> float:
        """Calculate how balanced the difficulty distribution is"""
        
        total = statistics.total_solved
        
        if total == 0:
            return 0.0
        
        easy = statistics.easy_solved
        medium = statistics.medium_solved
        hard = statistics.hard_solved
        
        # Ideal distribution: 40% easy, 50% medium, 10% hard
        ideal = {'easy': 0.4, 'medium': 0.5, 'hard': 0.1}
        actual = {
            'easy': easy / total,
            'medium': medium / total,
            'hard': hard / total
        }
        
        # Calculate deviation from ideal
        deviation = sum(abs(actual[k] - ideal[k]) for k in ideal.keys())
        
        # Convert to 0-100 scale (less deviation = higher score)
        balance_score = max(0.0, 100 - (deviation * 100))
        
        return round(balance_score, 2)
    
    @staticmethod
    def calculate_topic_coverage(db: Session, user_id: UUID) -> float:
        """Calculate how many different topics have been practiced"""
        
        total_topics = 25  # Total important topics
        
        covered_topics = db.query(LeetCodeTopicStats).filter(
            LeetCodeTopicStats.user_id == user_id,
            LeetCodeTopicStats.solved_count >= 2  # At least 2 problems
        ).count()
        
        coverage = (covered_topics / total_topics) * 100
        
        return round(min(100.0, coverage), 2)
    
    @staticmethod
    def determine_coding_level(statistics: LeetCodeStatistics) -> str:
        """Determine overall coding level"""
        
        total = statistics.total_solved
        hard = statistics.hard_solved
        
        if total >= 500 and hard >= 50:
            return "expert"
        elif total >= 300 and hard >= 20:
            return "advanced"
        elif total >= 150 and hard >= 5:
            return "intermediate"
        elif total >= 50:
            return "beginner"
        else:
            return "novice"
    
    @staticmethod
    def determine_placement_readiness(
        statistics: LeetCodeStatistics,
        consistency_score: float,
        difficulty_balance: float,
        topic_coverage: float
    ) -> str:
        """Determine placement interview readiness"""
        
        total = statistics.total_solved
        medium = statistics.medium_solved
        hard = statistics.hard_solved
        
        # Scoring criteria
        problems_score = min(100, (total / 200) * 100)  # 200 problems = 100%
        medium_score = min(100, (medium / 100) * 100)   # 100 medium = 100%
        hard_score = min(100, (hard / 30) * 100)         # 30 hard = 100%
        
        # Overall readiness score
        readiness_score = (
            problems_score * 0.3 +
            medium_score * 0.3 +
            hard_score * 0.2 +
            consistency_score * 0.1 +
            topic_coverage * 0.1
        )
        
        if readiness_score >= 80:
            return "well_prepared"
        elif readiness_score >= 60:
            return "ready"
        elif readiness_score >= 40:
            return "partially_ready"
        else:
            return "not_ready"
    
    @staticmethod
    def generate_assessment(db: Session, user_id: UUID) -> Optional[LeetCodeAssessment]:
        """Generate complete coding assessment"""
        
        # Get statistics
        statistics = db.query(LeetCodeStatistics).filter(
            LeetCodeStatistics.user_id == user_id
        ).first()
        
        if not statistics or statistics.total_solved == 0:
            return None
        
        # Assess topics
        topic_assessment = LeetCodeAnalytics.assess_all_topics(db, user_id)
        
        # Calculate scores
        consistency_score = LeetCodeAnalytics.calculate_consistency_score(db, user_id)
        difficulty_balance = LeetCodeAnalytics.calculate_difficulty_balance(statistics)
        topic_coverage = LeetCodeAnalytics.calculate_topic_coverage(db, user_id)
        
        # Determine levels
        coding_level = LeetCodeAnalytics.determine_coding_level(statistics)
        placement_readiness = LeetCodeAnalytics.determine_placement_readiness(
            statistics,
            consistency_score,
            difficulty_balance,
            topic_coverage
        )
        
        # Generate summary
        overall_summary = LeetCodeAnalytics._generate_summary(
            statistics,
            coding_level,
            placement_readiness,
            consistency_score,
            difficulty_balance,
            topic_coverage
        )
        
        # Generate recommendations
        recommendations = LeetCodeAnalytics._generate_recommendations(
            topic_assessment,
            statistics,
            consistency_score,
            difficulty_balance
        )
        
        # Create or update assessment
        assessment = db.query(LeetCodeAssessment).filter(
            LeetCodeAssessment.user_id == user_id
        ).order_by(LeetCodeAssessment.created_at.desc()).first()
        
        # Always create new assessment for history
        assessment = LeetCodeAssessment(
            user_id=user_id,
            overall_summary=overall_summary,
            coding_level=coding_level,
            placement_readiness=placement_readiness,
            strengths=topic_assessment['strong'][:5],  # Top 5 strengths
            weaknesses=topic_assessment['weak'] + topic_assessment['moderate'][:3],
            recommendations=recommendations,
            consistency_score=consistency_score,
            difficulty_balance_score=difficulty_balance,
            topic_coverage_score=topic_coverage
        )
        
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        
        return assessment
    
    @staticmethod
    def _generate_summary(
        statistics: LeetCodeStatistics,
        coding_level: str,
        placement_readiness: str,
        consistency_score: float,
        difficulty_balance: float,
        topic_coverage: float
    ) -> str:
        """Generate overall summary text"""
        
        total = statistics.total_solved
        easy = statistics.easy_solved
        medium = statistics.medium_solved
        hard = statistics.hard_solved
        
        level_text = {
            "expert": "Expert level coder with extensive problem-solving experience",
            "advanced": "Advanced coder with strong problem-solving skills",
            "intermediate": "Intermediate coder with solid foundation",
            "beginner": "Beginner coder building problem-solving skills",
            "novice": "Starting the coding journey"
        }
        
        readiness_text = {
            "well_prepared": "Well prepared for placement interviews",
            "ready": "Ready for most placement interviews with continued practice",
            "partially_ready": "Partially ready, needs more focused practice",
            "not_ready": "Needs significant preparation before interviews"
        }
        
        summary = f"""
You have solved {total} problems on LeetCode ({easy} Easy, {medium} Medium, {hard} Hard).

Coding Level: {level_text.get(coding_level, 'Developing')}
Placement Readiness: {readiness_text.get(placement_readiness, 'In progress')}

Performance Metrics:
- Coding Consistency: {consistency_score}%
- Difficulty Balance: {difficulty_balance}%
- Topic Coverage: {topic_coverage}%

Your profile shows {'strong' if total >= 150 else 'developing'} problem-solving capabilities.
{'Continue your excellent work!' if consistency_score >= 70 else 'Focus on consistent daily practice.'}
        """.strip()
        
        return summary
    
    @staticmethod
    def _generate_recommendations(
        topic_assessment: Dict,
        statistics: LeetCodeStatistics,
        consistency_score: float,
        difficulty_balance: float
    ) -> List[Dict]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        # Consistency recommendation
        if consistency_score < 50:
            recommendations.append({
                "type": "consistency",
                "priority": "high",
                "title": "Improve Coding Consistency",
                "description": "Solve at least 2-3 problems daily to build consistent habits."
            })
        
        # Difficulty recommendation
        easy_ratio = statistics.easy_solved / max(1, statistics.total_solved)
        
        if easy_ratio > 0.6:
            recommendations.append({
                "type": "difficulty",
                "priority": "high",
                "title": "Challenge Yourself with Medium Problems",
                "description": "You're solving too many easy problems. Focus 70% effort on medium difficulty."
            })
        
        if statistics.hard_solved < 10 and statistics.total_solved > 50:
            recommendations.append({
                "type": "difficulty",
                "priority": "medium",
                "title": "Start Attempting Hard Problems",
                "description": "Begin solving hard problems to prepare for advanced interview questions."
            })
        
        # Topic recommendations
        weak_topics = topic_assessment.get('weak', [])
        
        if weak_topics:
            top_weak = weak_topics[:3]
            recommendations.append({
                "type": "topics",
                "priority": "high",
                "title": "Strengthen Weak Topics",
                "description": f"Focus on: {', '.join([t['name'] for t in top_weak])}"
            })
        
        # Coverage recommendation
        if len(topic_assessment.get('strong', [])) < 5:
            recommendations.append({
                "type": "coverage",
                "priority": "medium",
                "title": "Expand Topic Coverage",
                "description": "Practice problems from different topics to build well-rounded skills."
            })
        
        return recommendations
