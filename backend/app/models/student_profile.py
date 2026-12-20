import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON
from sqlalchemy import Uuid as UUID

from app.db.base_class import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)
    
    # Career Information
    dream_role = Column(String(255), default="software-engineer")  # Career goal
    leetcode_username = Column(String(255))  # Connected LeetCode account
    
    # Academic Info
    college_name = Column(String(255))
    degree = Column(String(255))  # B.Tech, B.Sc, etc.
    branch = Column(String(255))  # CSE, ECE, etc.
    semester = Column(Integer)
    year = Column(Integer)
    roll_number = Column(String(255))
    
    # Learning Preferences
    explanation_style = Column(String(255), default="balanced")  # simple, detailed, visual, balanced
    preferred_language = Column(String(255), default="en")
    learning_pace = Column(String(255), default="medium")  # slow, medium, fast
    
    # Goals
    target_cgpa = Column(String(255))
    career_goal = Column(String(255))
    target_companies = Column(JSON, default=list)
    
    # Stats
    study_streak = Column(Integer, default=0)
    last_study_date = Column(DateTime)
    total_study_hours = Column(Integer, default=0)
    
    # Onboarding
    onboarding_completed = Column(String(255), default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
