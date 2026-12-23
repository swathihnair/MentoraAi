import uuid
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (
        UniqueConstraint("user_id", "semester", "name", name="uq_subject_user_semester_name"),
        UniqueConstraint("user_id", "semester", "code", name="uq_subject_user_semester_code"),
    )
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    semester = Column(Integer, nullable=True, index=True)
    name = Column(String(255), nullable=False)
    code = Column(String(255))
    description = Column(Text)
    credits = Column(Integer)
    difficulty_level = Column(String(32), default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    topics = relationship("Topic", back_populates="subject")
    units = relationship("SubjectUnit", back_populates="subject", order_by="SubjectUnit.name")
    exam_records = relationship("Exam", secondary="exam_subject_links", back_populates="subjects")


class SubjectUnit(Base):
    __tablename__ = "subject_units"
    __table_args__ = (
        UniqueConstraint("subject_id", "name", name="uq_subject_unit_name"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject_id = Column(UUID(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    subject = relationship("Subject", back_populates="units")
    topics = relationship("Topic", back_populates="unit", order_by="Topic.name")


class Topic(Base):
    __tablename__ = "topics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject_id = Column(UUID(as_uuid=True), ForeignKey("subjects.id"), nullable=False)
    unit_id = Column(UUID(as_uuid=True), ForeignKey("subject_units.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    difficulty_level = Column(String(255), default="medium")
    status = Column(String(32), nullable=False, default="not_started", server_default="not_started")
    is_weak_area = Column(Boolean, nullable=False, default=False, server_default="0")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    subject = relationship("Subject", back_populates="topics")
    unit = relationship("SubjectUnit", back_populates="topics")
    mastery_records = relationship("TopicMastery", back_populates="topic")
    exams = relationship("Exam", secondary="exam_topic_links", back_populates="topics")
