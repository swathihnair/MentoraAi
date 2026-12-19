"""Career Readiness Models"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON, Float, Boolean
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class CareerReadinessProfile(Base):
    __tablename__ = "career_readiness_profiles"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, unique=True, index=True)
    dream_role = Column(String(255), nullable=False, default="software-engineer")
    overall_readiness_score = Column(Float, default=0.0)
    leetcode_readiness_score = Column(Float, default=0.0)
    github_readiness_score = Column(Float, default=0.0)
    readiness_level = Column(String(255))
    last_analyzed_at = Column(DateTime)
    analysis_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubAnalysis(Base):
    __tablename__ = "github_analyses"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    github_username = Column(String(255), nullable=False, index=True)
    github_id = Column(Integer)
    profile_url = Column(String(255))
    avatar_url = Column(String(255))
    public_repos = Column(Integer, default=0)
    total_stars = Column(Integer, default=0)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    active_repos = Column(Integer, default=0)
    forked_repos = Column(Integer, default=0)
    original_repos = Column(Integer, default=0)
    language_distribution = Column(JSON, default=dict)
    primary_language = Column(String(255))
    total_languages = Column(Integer, default=0)
    total_commits = Column(Integer, default=0)
    commits_last_year = Column(Integer, default=0)
    contribution_streak = Column(Integer, default=0)
    avg_commits_per_week = Column(Float, default=0.0)
    repos_with_readme = Column(Integer, default=0)
    repos_with_description = Column(Integer, default=0)
    repos_with_topics = Column(Integer, default=0)
    documentation_score = Column(Float, default=0.0)
    last_commit_date = Column(DateTime)
    account_age_days = Column(Integer)
    is_active = Column(Boolean, default=True)
    top_repositories = Column(JSON, default=list)
    sync_status = Column(String(255), default="pending")
    sync_error = Column(Text)
    last_synced_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RoleRequirement(Base):
    __tablename__ = "role_requirements"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    role_name = Column(String(255), nullable=False, unique=True, index=True)
    role_display_name = Column(String(255), nullable=False)
    role_description = Column(Text)
    required_languages = Column(JSON, default=list)
    preferred_languages = Column(JSON, default=list)
    required_dsa_topics = Column(JSON, default=list)
    preferred_dsa_topics = Column(JSON, default=list)
    min_repositories = Column(Integer, default=5)
    min_commits = Column(Integer, default=50)
    min_documentation_score = Column(Float, default=50.0)
    min_problems_solved = Column(Integer, default=100)
    min_medium_problems = Column(Integer, default=30)
    min_hard_problems = Column(Integer, default=5)
    leetcode_weight = Column(Float, default=0.5)
    github_weight = Column(Float, default=0.5)
    scoring_criteria = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ImprovementRoadmap(Base):
    __tablename__ = "improvement_roadmaps"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    target_role = Column(String(255), nullable=False)
    current_readiness_score = Column(Float, default=0.0)
    target_readiness_score = Column(Float, default=80.0)
    skill_gaps = Column(JSON, default=list)
    strength_areas = Column(JSON, default=list)
    missing_languages = Column(JSON, default=list)
    weak_languages = Column(JSON, default=list)
    weak_dsa_topics = Column(JSON, default=list)
    missing_dsa_topics = Column(JSON, default=list)
    github_recommendations = Column(JSON, default=list)
    immediate_actions = Column(JSON, default=list)
    short_term_actions = Column(JSON, default=list)
    long_term_actions = Column(JSON, default=list)
    estimated_weeks = Column(Integer)
    weekly_hours_required = Column(Float)
    overall_summary = Column(Text)
    next_steps = Column(Text)
    progress_data = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CareerReadinessHistory(Base):
    __tablename__ = "career_readiness_history"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    dream_role = Column(String(255), nullable=False)
    overall_readiness_score = Column(Float, default=0.0)
    leetcode_readiness_score = Column(Float, default=0.0)
    github_readiness_score = Column(Float, default=0.0)
    leetcode_problems_solved = Column(Integer, default=0)
    github_repos_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
