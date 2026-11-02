import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Date, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Attendance(Base):
    __tablename__ = "attendance"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    subject = Column(String, nullable=False)
    classes_conducted = Column(Integer, default=0)
    classes_attended = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Assessment(Base):
    __tablename__ = "assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    subject = Column(String, nullable=False)
    assessment_type = Column(String, nullable=False)  # IA1, IA2, IA3, CT1, CT2, Semester
    max_marks = Column(Float, nullable=False)
    obtained_marks = Column(Float)
    
    date = Column(Date)
    semester = Column(Integer)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Assignment(Base):
    __tablename__ = "assignments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String, nullable=False)
    subject = Column(String)
    description = Column(Text)
    
    due_date = Column(DateTime, nullable=False)
    status = Column(String, default="pending")  # pending, in_progress, completed, submitted, graded
    
    submission_date = Column(DateTime)
    marks_obtained = Column(Float)
    max_marks = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String, nullable=False)
    subject = Column(String)
    exam_type = Column(String)  # mid_term, final, competitive
    
    exam_date = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer)
    
    syllabus_coverage = Column(Text)
    preparation_status = Column(String, default="not_started")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
