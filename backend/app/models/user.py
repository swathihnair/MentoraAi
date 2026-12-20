import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    student_id = Column(String(255), unique=True, nullable=True)  # Student ID/Roll number
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # resources = relationship("LearningResource", back_populates="user", cascade="all, delete-orphan", foreign_keys="LearningResource.user_id")
    # conversations = relationship("TutorConversation", back_populates="user", cascade="all, delete-orphan", foreign_keys="TutorConversation.user_id")
