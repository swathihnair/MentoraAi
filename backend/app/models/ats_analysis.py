"""ATS Resume Analysis Models"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Text, JSON, Boolean
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class ATSAnalysis(Base):
    """Store ATS analysis results for resume vs job description"""
    __tablename__ = "ats_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Resume and Job Description
    original_resume_path = Column(String(500))  # Supabase storage path
    job_description = Column(Text, nullable=False)
    target_role = Column(String(255))  # Job title from JD
    
    # ATS Scores
    ats_compatibility_score = Column(Float)  # 0-100
    job_match_score = Column(Float)  # 0-100
    technical_skills_match = Column(Float)  # 0-100
    experience_relevance = Column(Float)  # 0-100
    education_relevance = Column(Float)  # 0-100
    
    # Analysis Results
    missing_keywords = Column(JSON, default=list)  # List of missing keywords
    found_keywords = Column(JSON, default=list)  # List of found keywords
    missing_skills = Column(JSON, default=list)  # List of missing skills
    found_skills = Column(JSON, default=list)  # List of found skills
    formatting_issues = Column(JSON, default=list)  # List of formatting/readability issues
    
    # Metadata
    analysis_data = Column(JSON)  # Full analysis details
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    suggestions = relationship("ATSSuggestion", back_populates="analysis", cascade="all, delete-orphan")
    corrected_resume = relationship("CorrectedResume", back_populates="analysis", uselist=False, cascade="all, delete-orphan")


class ATSSuggestion(Base):
    """Store AI-generated suggestions for resume improvement"""
    __tablename__ = "ats_suggestions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id = Column(UUID(as_uuid=True), ForeignKey("ats_analyses.id"), nullable=False)
    
    # Suggestion details
    section = Column(String(100))  # professional_summary, technical_skills, experience, education, achievements, grammar
    priority = Column(String(50), default="medium")  # high, medium, low
    
    original_text = Column(Text)  # Original text from resume
    suggested_text = Column(Text)  # AI-improved text
    
    reasoning = Column(Text)  # Why this change is suggested
    is_accepted = Column(Boolean, default=False)  # Whether student accepted this suggestion
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("ATSAnalysis", back_populates="suggestions")


class CorrectedResume(Base):
    """Store the final corrected resume"""
    __tablename__ = "corrected_resumes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id = Column(UUID(as_uuid=True), ForeignKey("ats_analyses.id"), nullable=False)
    
    # Corrected content
    corrected_text = Column(Text)  # Plain text version
    corrected_data = Column(JSON)  # Structured resume data
    
    # Files
    pdf_path = Column(String(500))  # Supabase storage path to PDF
    docx_path = Column(String(500))  # Supabase storage path to DOCX
    
    # Metadata
    is_final = Column(Boolean, default=False)
    download_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    analysis = relationship("ATSAnalysis", back_populates="corrected_resume")
