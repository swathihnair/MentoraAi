import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Boolean, JSON, UniqueConstraint
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class StudyPlan(Base):
    __tablename__ = "study_plans"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    daily_study_hours = Column(Integer)  # Minutes
    status = Column(String(255), default="active")  # active, completed, paused
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # user = relationship("User", back_populates="study_plans")
    sessions = relationship("StudySession", back_populates="study_plan", cascade="all, delete-orphan")


class StudySession(Base):
    __tablename__ = "study_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    study_plan_id = Column(UUID(as_uuid=True), ForeignKey("study_plans.id"), nullable=False)
    
    subject = Column(String(255), nullable=False)
    topic = Column(String(255))
    
    scheduled_start = Column(DateTime, nullable=False)
    scheduled_end = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    
    actual_start = Column(DateTime)
    actual_end = Column(DateTime)
    
    status = Column(String(255), default="scheduled")  # scheduled, in_progress, completed, skipped
    completion_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    study_plan = relationship("StudyPlan", back_populates="sessions")


class StudyAvailabilityPreferences(Base):
    __tablename__ = "study_availability_preferences"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_study_availability_preferences_user_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    weekly_availability = Column(JSON, nullable=False)
    recurring_unavailable_periods = Column(JSON, nullable=False)
    max_daily_study_minutes = Column(Integer, nullable=False)
    preferred_min_session_minutes = Column(Integer, nullable=False)
    preferred_max_session_minutes = Column(Integer, nullable=False)
    break_duration_minutes = Column(Integer, nullable=False)
    max_continuous_study_minutes = Column(Integer, nullable=False)
    preferred_study_periods = Column(JSON, nullable=False)
    revision_days_before_exam = Column(Integer, nullable=False)
    reserve_day_before_exam = Column(Boolean, nullable=False)
    revision_sessions_per_topic = Column(Integer)
    buffer_between_major_sessions = Column(Boolean, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
