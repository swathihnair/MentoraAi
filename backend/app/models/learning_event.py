import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class LearningEvent(Base):
    __tablename__ = "learning_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    event_type = Column(String(255), nullable=False)  # question_asked, quiz_attempted, resource_viewed, etc.
    subject = Column(String(255))
    topic = Column(String(255))
    
    performance_score = Column(Float)  # 0.0 to 1.0
    time_spent_seconds = Column(Integer)
    
    event_metadata = Column(JSON, default=dict)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    # user = relationship("User", back_populates="learning_events")


class TopicMastery(Base):
    __tablename__ = "topic_mastery"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    topic_id = Column(UUID(as_uuid=True), ForeignKey("topics.id"), nullable=False)
    
    mastery_level = Column(Float, default=0.0)  # 0.0 to 1.0
    confidence_score = Column(Float, default=0.0)
    
    attempts_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    
    last_practiced = Column(DateTime)
    next_review_date = Column(DateTime)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    topic = relationship("Topic", back_populates="mastery_records")


class MistakeRecord(Base):
    __tablename__ = "mistake_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    subject = Column(String(255))
    topic = Column(String(255))
    mistake_type = Column(String(255))
    description = Column(Text)
    
    occurrence_count = Column(Integer, default=1)
    last_occurred = Column(DateTime, default=datetime.utcnow)
    
    resolved = Column(String(255), default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
