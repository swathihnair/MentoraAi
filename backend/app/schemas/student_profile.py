from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List


class StudentProfileBase(BaseModel):
    college_name: Optional[str] = None
    degree: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = None
    year: Optional[int] = None
    roll_number: Optional[str] = None
    explanation_style: str = "balanced"
    preferred_language: str = "en"
    learning_pace: str = "medium"
    target_cgpa: Optional[str] = None
    career_goal: Optional[str] = None
    target_companies: List[str] = []


class StudentProfileCreate(StudentProfileBase):
    pass


class StudentProfileUpdate(StudentProfileBase):
    pass


class StudentProfileResponse(StudentProfileBase):
    id: UUID
    user_id: UUID
    study_streak: int
    last_study_date: Optional[datetime]
    total_study_hours: int
    onboarding_completed: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}
