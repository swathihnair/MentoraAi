import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Quiz(Base):
    __tablename__ = "quizzes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    resource_id = Column(UUID(as_uuid=True), ForeignKey("learning_resources.id"))
    
    title = Column(String(255), nullable=False)
    subject = Column(String(255))
    topic = Column(String(255))
    
    difficulty = Column(String(255))
    time_limit_minutes = Column(Integer)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quiz_id = Column(UUID(as_uuid=True), ForeignKey("quizzes.id"), nullable=False)
    
    question_text = Column(Text, nullable=False)
    question_type = Column(String(255), nullable=False)  # mcq, true_false, short_answer
    
    options = Column(JSON)  # For MCQ
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text)
    
    points = Column(Integer, default=1)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quiz_id = Column(UUID(as_uuid=True), ForeignKey("quizzes.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    score = Column(Float)
    max_score = Column(Float)
    percentage = Column(Float)
    
    answers = Column(JSON)  # User's answers
    time_taken_seconds = Column(Integer)
    
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="attempts")
