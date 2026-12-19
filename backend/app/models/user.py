import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class User(Base):
    __tablename__ = "users"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    student_id = Column(String(255), unique=True, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Module 1 – AI Tutor
    conversations = relationship("TutorConversation", back_populates="user", cascade="all, delete-orphan")
    learning_events = relationship("LearningEvent", back_populates="user", cascade="all, delete-orphan")

    # Study Hub
    resources = relationship("LearningResource", back_populates="user", cascade="all, delete-orphan")

    # Planner
    study_plans = relationship("StudyPlan", back_populates="user", cascade="all, delete-orphan")

    # Notifications
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
