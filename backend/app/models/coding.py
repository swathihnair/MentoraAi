import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class CodingActivity(Base):
    __tablename__ = "coding_activities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    platform = Column(String)  # leetcode, codeforces, hackerrank, etc.
    problem_name = Column(String, nullable=False)
    problem_link = Column(String)
    
    difficulty = Column(String)  # easy, medium, hard
    topic = Column(String)
    
    status = Column(String)  # solved, attempted, to_revisit
    time_taken_minutes = Column(Integer)
    
    notes = Column(Text)
    solution_link = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False)
    category = Column(String)  # programming, framework, tool, soft_skill
    proficiency = Column(String)  # beginner, intermediate, advanced, expert
    
    years_experience = Column(Integer)
    
    verified = Column(String, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
