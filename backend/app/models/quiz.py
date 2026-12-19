import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    resource_id = Column(GUID(), ForeignKey("learning_resources.id"))
    title = Column(String(255), nullable=False)
    subject = Column(String(255))
    topic = Column(String(255))
    difficulty = Column(String(50))
    time_limit_minutes = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    resource = relationship("LearningResource", back_populates="quizzes")
    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    quiz_id = Column(GUID(), ForeignKey("quizzes.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50), nullable=False)
    options = Column(JSON)
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text)
    points = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    quiz_id = Column(GUID(), ForeignKey("quizzes.id"), nullable=False)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    score = Column(Float)
    max_score = Column(Float)
    percentage = Column(Float)
    answers = Column(JSON)
    time_taken_seconds = Column(Integer)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)

    quiz = relationship("Quiz", back_populates="attempts")
