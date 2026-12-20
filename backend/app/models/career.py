import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Date, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Certificate(Base):
    __tablename__ = "certificates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(255), nullable=False)
    issuer = Column(String(255), nullable=False)
    category = Column(String(255))  # course, achievement, certification
    
    issue_date = Column(Date)
    expiry_date = Column(Date)
    
    credential_id = Column(String(255))
    credential_url = Column(String(255))
    file_path = Column(String(255))
    
    skills_gained = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Interview(Base):
    __tablename__ = "interviews"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    interview_type = Column(String(255), nullable=False)  # technical, hr, behavioral
    role = Column(String(255))
    company = Column(String(255))
    
    questions = Column(JSON, default=list)
    answers = Column(JSON, default=list)
    
    feedback = Column(JSON)
    overall_score = Column(Integer)
    
    duration_minutes = Column(Integer)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    recommendation_type = Column(String(255), nullable=False)  # job, internship, course, certification
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    link = Column(String(255))
    
    relevance_score = Column(Integer)  # 0 to 100
    reasoning = Column(Text)
    
    status = Column(String(255), default="new")  # new, viewed, saved, applied, dismissed
    
    created_at = Column(DateTime, default=datetime.utcnow)
