import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    resource_type = Column(String(255), nullable=False)
    file_path = Column(String(500))
    file_size = Column(Integer)
    content_hash = Column(String(64))
    file_modified_at = Column(DateTime)
    subject = Column(String(255))
    topic = Column(String(255))
    content = Column(Text)
    summary = Column(Text)
    processing_status = Column(String(50), default="pending")
    error_message = Column(Text)
    access_count = Column(Integer, nullable=False, default=0, server_default="0")
    last_accessed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="resources")
    chunks = relationship("DocumentChunk", back_populates="resource", cascade="all, delete-orphan")
    flashcards = relationship("Flashcard", back_populates="resource", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="resource", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    resource_id = Column(GUID(), ForeignKey("learning_resources.id"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding_json = Column(Text)
    page_number = Column(Integer)
    section = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    resource = relationship("LearningResource", back_populates="chunks")
