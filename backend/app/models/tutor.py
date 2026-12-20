import uuid
from datetime import datetime
from sqlalchemy import Column, String, ForeignKey, DateTime, Text, Boolean, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class TutorConversation(Base):
    __tablename__ = "tutor_conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(255))
    subject = Column(String(255))
    topic = Column(String(255))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # user = relationship("User", back_populates="conversations")
    messages = relationship("TutorMessage", back_populates="conversation", cascade="all, delete-orphan")


class TutorMessage(Base):
    __tablename__ = "tutor_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("tutor_conversations.id"), nullable=False)
    
    role = Column(String(255), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    
    # Context used
    context_sources = Column(JSON, default=list)
    
    # Feedback
    was_helpful = Column(Boolean)
    feedback_text = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("TutorConversation", back_populates="messages")
