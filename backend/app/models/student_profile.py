import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, JSON
from app.db.base_class import Base, GUID


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), unique=True, nullable=False)
    dream_role = Column(String(255), default="software-engineer")
    leetcode_username = Column(String(255))
    college_name = Column(String(255))
    degree = Column(String(255))
    branch = Column(String(255))
    semester = Column(Integer)
    year = Column(Integer)
    roll_number = Column(String(255))
    explanation_style = Column(String(255), default="balanced")
    preferred_language = Column(String(255), default="en")
    learning_pace = Column(String(255), default="medium")
    target_cgpa = Column(String(255))
    career_goal = Column(String(255))
    target_companies = Column(JSON, default=list)
    study_streak = Column(Integer, default=0)
    last_study_date = Column(DateTime)
    total_study_hours = Column(Integer, default=0)
    onboarding_completed = Column(String(255), default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
