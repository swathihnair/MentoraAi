import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Text
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class LearningResource(Base):
    __tablename__ = "learning_resources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(255), nullable=False)
    resource_type = Column(String(255), nullable=False)  # pdf, docx, pptx, note, voice_note, url
    file_path = Column(String(255))
    file_size = Column(Integer)
    
    subject = Column(String(255))
    topic = Column(String(255))
    
    content = Column(Text)  # Extracted text
    summary = Column(Text)
    
    processing_status = Column(String(255), default="pending")  # pending, processing, completed, failed
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # user = relationship("User", back_populates="resources")
    chunks = relationship("DocumentChunk", back_populates="resource", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=False)
    
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    # embedding = Column(Vector(1536))  # Removed for SQLite compatibility
    
    extra_metadata = Column(Text)  # page number, section, etc.
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    resource = relationship("LearningResource", back_populates="chunks")
