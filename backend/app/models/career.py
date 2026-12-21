"""
Career Readiness Models

Models for career readiness assessment, GitHub analysis, and improvement roadmaps.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON, Float, Boolean
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class CareerReadinessProfile(Base):
    """Overall career readiness profile for a student"""
    __tablename__ = "career_readiness_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True, index=True)
    
    # Role information
    dream_role = Column(String(255), nullable=False, default="software-engineer")
    
    # Overall scores
    overall_readiness_score = Column(Float, default=0.0)  # 0-100
    leetcode_readiness_score = Column(Float, default=0.0)  # 0-100
    github_readiness_score = Column(Float, default=0.0)  # 0-100
    
    # Readiness level
    readiness_level = Column(String(255))  # not_ready, partially_ready, ready, well_prepared
    
    # Analysis metadata
    last_analyzed_at = Column(DateTime)
    analysis_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubAnalysis(Base):
    """GitHub profile analysis and metrics"""
    __tablename__ = "github_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # GitHub profile info
    github_username = Column(String(255), nullable=False, index=True)
    github_id = Column(Integer)
    profile_url = Column(String(255))
    avatar_url = Column(String(255))
    
    # Basic metrics
    public_repos = Column(Integer, default=0)
    total_stars = Column(Integer, default=0)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    
    # Repository analysis
    active_repos = Column(Integer, default=0)  # Repos with recent activity
    forked_repos = Column(Integer, default=0)
    original_repos = Column(Integer, default=0)
    
    # Language distribution (percentage-based)
    language_distribution = Column(JSON, default=dict)  # {"Python": 45.2, "JavaScript": 30.1, ...}
    primary_language = Column(String(255))
    total_languages = Column(Integer, default=0)
    
    # Contribution metrics
    total_commits = Column(Integer, default=0)
    commits_last_year = Column(Integer, default=0)
    contribution_streak = Column(Integer, default=0)  # Longest streak
    avg_commits_per_week = Column(Float, default=0.0)
    
    # Code quality indicators
    repos_with_readme = Column(Integer, default=0)
    repos_with_description = Column(Integer, default=0)
    repos_with_topics = Column(Integer, default=0)
    documentation_score = Column(Float, default=0.0)  # 0-100
    
    # Activity analysis
    last_commit_date = Column(DateTime)
    account_age_days = Column(Integer)
    is_active = Column(Boolean, default=True)  # Active in last 30 days
    
    # Repository details (top repos)
    top_repositories = Column(JSON, default=list)  # List of top repo details
    
    # Sync status
    sync_status = Column(String(255), default="pending")  # pending, syncing, success, failed
    sync_error = Column(Text)
    last_synced_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RoleRequirement(Base):
    """Role-specific requirements and scoring criteria"""
    __tablename__ = "role_requirements"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    role_name = Column(String(255), nullable=False, unique=True, index=True)
    role_display_name = Column(String(255), nullable=False)
    role_description = Column(Text)
    
    # Required languages
    required_languages = Column(JSON, default=list)  # ["Python", "Java", "JavaScript"]
    preferred_languages = Column(JSON, default=list)  # ["C++", "Go"]
    
    # Required DSA topics
    required_dsa_topics = Column(JSON, default=list)  # ["Arrays", "Trees", "Graphs"]
    preferred_dsa_topics = Column(JSON, default=list)  # ["Dynamic Programming"]
    
    # GitHub requirements
    min_repositories = Column(Integer, default=5)
    min_commits = Column(Integer, default=50)
    min_documentation_score = Column(Float, default=50.0)
    
    # LeetCode requirements
    min_problems_solved = Column(Integer, default=100)
    min_medium_problems = Column(Integer, default=30)
    min_hard_problems = Column(Integer, default=5)
    
    # Scoring weights
    leetcode_weight = Column(Float, default=0.5)  # 50%
    github_weight = Column(Float, default=0.5)  # 50%
    
    # Detailed scoring weights
    scoring_criteria = Column(JSON, default=dict)  # Detailed breakdown
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ImprovementRoadmap(Base):
    """Personalized improvement roadmap based on gap analysis"""
    __tablename__ = "improvement_roadmaps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Role context
    target_role = Column(String(255), nullable=False)
    current_readiness_score = Column(Float, default=0.0)
    target_readiness_score = Column(Float, default=80.0)
    
    # Gap analysis
    skill_gaps = Column(JSON, default=list)  # Missing or weak skills
    strength_areas = Column(JSON, default=list)  # Already strong areas
    
    # Language gaps
    missing_languages = Column(JSON, default=list)  # Languages to learn
    weak_languages = Column(JSON, default=list)  # Languages to strengthen
    
    # DSA gaps
    weak_dsa_topics = Column(JSON, default=list)  # Topics needing practice
    missing_dsa_topics = Column(JSON, default=list)  # Topics not attempted
    
    # GitHub improvements
    github_recommendations = Column(JSON, default=list)  # Project/contribution suggestions
    
    # Prioritized action items
    immediate_actions = Column(JSON, default=list)  # High priority (Week 1-2)
    short_term_actions = Column(JSON, default=list)  # Medium priority (Week 3-6)
    long_term_actions = Column(JSON, default=list)  # Low priority (Week 7+)
    
    # Timeline
    estimated_weeks = Column(Integer)
    weekly_hours_required = Column(Float)
    
    # Overall recommendation
    overall_summary = Column(Text)
    next_steps = Column(Text)
    
    # Progress tracking
    progress_data = Column(JSON, default=dict)  # Track completed actions
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CareerReadinessHistory(Base):
    """Historical tracking of career readiness scores"""
    __tablename__ = "career_readiness_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    dream_role = Column(String(255), nullable=False)
    
    # Scores at this point in time
    overall_readiness_score = Column(Float, default=0.0)
    leetcode_readiness_score = Column(Float, default=0.0)
    github_readiness_score = Column(Float, default=0.0)
    
    # Snapshot data
    leetcode_problems_solved = Column(Integer, default=0)
    github_repos_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
