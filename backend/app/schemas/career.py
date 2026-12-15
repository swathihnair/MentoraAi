from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List, Dict
from enum import Enum


class InterviewType(str, Enum):
    technical = "technical"
    hr = "hr"
    behavioral = "behavioral"


class RecommendationType(str, Enum):
    job = "job"
    internship = "internship"
    certification = "certification"
    company = "company"


class CertificateBase(BaseModel):
    name: str
    issuing_organization: str
    issue_date: datetime
    expiry_date: Optional[datetime] = None
    credential_url: Optional[str] = None
    category: Optional[str] = None


class CertificateCreate(CertificateBase):
    pass


class CertificateResponse(CertificateBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InterviewBase(BaseModel):
    interview_type: InterviewType
    company_name: Optional[str] = None
    position_title: Optional[str] = None
    interview_date: datetime
    duration_minutes: Optional[int] = None
    feedback: Optional[str] = None
    rating: Optional[int] = None  # 1-5 scale
    questions_discussed: Optional[List[str]] = None
    notes: Optional[str] = None


class InterviewCreate(InterviewBase):
    pass


class InterviewResponse(InterviewBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CareerRecommendationBase(BaseModel):
    recommendation_type: RecommendationType
    title: str
    description: Optional[str] = None
    relevance_score: float
    company_name: Optional[str] = None
    job_link: Optional[str] = None
    status: str = "new"  # new, viewed, saved, applied, dismissed


class CareerRecommendationCreate(CareerRecommendationBase):
    pass


class CareerRecommendationResponse(CareerRecommendationBase):
    id: UUID
    user_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
