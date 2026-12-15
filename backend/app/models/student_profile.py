import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.db.base_class import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)
    
    # Career Information
    dream_role = Column(String, default="software-engineer")  # Career goal
    leetcode_username = Column(String)  # Connected LeetCode account
    
    # Academic Info
    college_name = Column(String)
    degree = Column(String)  # B.Tech, B.Sc, etc.
    branch = Column(String)  # CSE, ECE, etc.
    semester = Column(Integer)
    year = Column(Integer)
    roll_number = Column(String)
    
    # Learning Preferences
    explanation_style = Column(String, default="balanced")  # simple, detailed, visual, balanced
    preferred_language = Column(String, default="en")
    learning_pace = Column(String, default="medium")  # slow, medium, fast
    
    # Goals
    target_cgpa = Column(String)
    career_goal = Column(String)
    target_companies = Column(JSON, default=list)
    
    # Stats
    study_streak = Column(Integer, default=0)
    last_study_date = Column(DateTime)
    total_study_hours = Column(Integer, default=0)
    
    # Onboarding
    onboarding_completed = Column(String, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
