import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Date, Text, Boolean, Table, UniqueConstraint
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


exam_subject_links = Table(
    "exam_subject_links",
    Base.metadata,
    Column("exam_id", UUID(as_uuid=True), ForeignKey("exams.id", ondelete="CASCADE"), primary_key=True),
    Column("subject_id", UUID(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), primary_key=True),
)

exam_topic_links = Table(
    "exam_topic_links",
    Base.metadata,
    Column("exam_id", UUID(as_uuid=True), ForeignKey("exams.id", ondelete="CASCADE"), primary_key=True),
    Column("topic_id", UUID(as_uuid=True), ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True),
)


class Attendance(Base):
    __tablename__ = "attendance"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    subject = Column(String(255), nullable=False)
    classes_conducted = Column(Integer, default=0)
    classes_attended = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Assessment(Base):
    __tablename__ = "assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    subject = Column(String(255), nullable=False)
    assessment_type = Column(String(255), nullable=False)  # IA1, IA2, IA3, CT1, CT2, Semester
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
    
    title = Column(String(255), nullable=False)
    subject = Column(String(255))
    description = Column(Text)
    
    due_date = Column(DateTime, nullable=False)
    status = Column(String(255), default="pending")  # pending, in_progress, completed, submitted, graded
    
    submission_date = Column(DateTime)
    marks_obtained = Column(Float)
    max_marks = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Exam(Base):
    __tablename__ = "exams"
    __table_args__ = (
        UniqueConstraint("user_id", "calendar_event_id", name="uq_exam_user_calendar_event"),
    )
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    calendar_event_id = Column(String(36), nullable=True)
    
    title = Column(String(255), nullable=False)
    subject = Column(String(255))
    exam_type = Column(String(255))  # mid_term, final, competitive
    
    exam_date = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer)
    
    syllabus_coverage = Column(Text)
    preparation_status = Column(String(255), default="not_started")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    subjects = relationship("Subject", secondary=exam_subject_links, back_populates="exam_records")
    topics = relationship("Topic", secondary=exam_topic_links, back_populates="exams")


class SemesterGradeCard(Base):
    __tablename__ = "semester_grade_cards"
    __table_args__ = (
        UniqueConstraint("user_id", "semester", name="uq_grade_card_user_semester"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    semester = Column(Integer, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=True)
    extraction_status = Column(String(255), nullable=False, default="pending")
    extraction_warnings = Column(Text, nullable=True)
    sgpa = Column(Float, nullable=True)
    total_credits = Column(Float, nullable=True)
    verified = Column(Boolean, nullable=False, default=False)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    courses = relationship("SemesterCourseGrade", cascade="all, delete-orphan", foreign_keys="SemesterCourseGrade.grade_card_id")


class SemesterCourseGrade(Base):
    __tablename__ = "semester_course_grades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grade_card_id = Column(UUID(as_uuid=True), ForeignKey("semester_grade_cards.id", ondelete="CASCADE"), nullable=False, index=True)
    course_code = Column(String(255), nullable=True)
    subject_name = Column(String(255), nullable=False)
    credits = Column(Float, nullable=False)
    awarded_grade = Column(String(255), nullable=False)
    grade_point = Column(Float, nullable=False)
    course_status = Column(String(255), nullable=False, default="passed")
    is_supplementary = Column(Boolean, nullable=False, default=False)
    is_repeated = Column(Boolean, nullable=False, default=False)
    attempt_number = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
