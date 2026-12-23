import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    title = Column(String(255), nullable=False)
    resource_type = Column(String(255), nullable=False)  # pdf, docx, pptx
    file_path = Column(String(500))
    file_size = Column(Integer)

    subject = Column(String(255))
    topic = Column(String(255))

    content = Column(Text)   # Full extracted text
    summary = Column(Text)   # AI-generated summary

    processing_status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    chunks = relationship("DocumentChunk", back_populates="resource", cascade="all, delete-orphan")
    flashcards = relationship("Flashcard", back_populates="resource", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="resource", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"), nullable=False)

    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding_json = Column(Text)   # JSON-serialized list of floats

    page_number = Column(Integer)
    section = Column(String(255))

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    resource = relationship("LearningResource", back_populates="chunks")
