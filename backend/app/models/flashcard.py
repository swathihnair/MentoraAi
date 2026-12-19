import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    resource_id = Column(GUID(), ForeignKey("learning_resources.id"))
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    subject = Column(String(255))
    topic = Column(String(255))
    difficulty = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    resource = relationship("LearningResource", back_populates="flashcards")
    progress = relationship("FlashcardProgress", back_populates="flashcard", uselist=False)


class FlashcardProgress(Base):
    __tablename__ = "flashcard_progress"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    flashcard_id = Column(GUID(), ForeignKey("flashcards.id"), unique=True, nullable=False)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    times_reviewed = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)
    last_reviewed = Column(DateTime)
    next_review = Column(DateTime)
    ease_factor = Column(Integer, default=2)
    interval_days = Column(Integer, default=1)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    flashcard = relationship("Flashcard", back_populates="progress")
