"""ATS Analysis Schemas"""

from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import List, Optional, Dict, Any


class ATSScoreResponse(BaseModel):
    """ATS Scores response"""
    ats_compatibility_score: float = Field(..., ge=0, le=100, description="Overall ATS compatibility (0-100)")
    job_match_score: float = Field(..., ge=0, le=100, description="Job description match (0-100)")
    technical_skills_match: float = Field(..., ge=0, le=100, description="Technical skills match (0-100)")
    experience_relevance: float = Field(..., ge=0, le=100, description="Experience relevance (0-100)")
    education_relevance: float = Field(..., ge=0, le=100, description="Education relevance (0-100)")


class KeywordMatchResponse(BaseModel):
    """Keyword and skills matching"""
    missing_keywords: List[str] = Field(default=[], description="Keywords found in JD but not in resume")
    found_keywords: List[str] = Field(default=[], description="Keywords present in both JD and resume")
    missing_skills: List[str] = Field(default=[], description="Required skills not in resume")
    found_skills: List[str] = Field(default=[], description="Skills present in resume matching JD")


class FormattingIssueResponse(BaseModel):
    """Formatting and readability issues"""
    issue: str
    severity: str = Field(..., description="high, medium, or low")
    recommendation: str


class ATSAnalysisResponse(BaseModel):
    """Complete ATS Analysis result"""
    analysis_id: UUID
    scores: ATSScoreResponse
    keyword_match: KeywordMatchResponse
    formatting_issues: List[FormattingIssueResponse]
    overall_assessment: str
    created_at: datetime
    
    model_config = {"from_attributes": True}


class ATSSuggestionCreate(BaseModel):
    """Create suggestion"""
    section: str = Field(..., description="professional_summary, technical_skills, experience, education, achievements, grammar, keywords")
    original_text: Optional[str] = None
    suggested_text: str
    reasoning: str
    priority: str = Field(default="medium", description="high, medium, low")


class ATSSuggestionResponse(BaseModel):
    """Suggestion response"""
    id: UUID
    section: str
    priority: str
    original_text: Optional[str]
    suggested_text: str
    reasoning: str
    is_accepted: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}


class CorrectedResumeResponse(BaseModel):
    """Corrected resume response"""
    id: UUID
    corrected_text: str
    pdf_url: Optional[str] = None
    docx_url: Optional[str] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class ResumeUploadRequest(BaseModel):
    """Resume upload file identifier"""
    file_path: str = Field(..., description="Path to uploaded file in Supabase")
    file_name: str = Field(..., description="Original file name")


class JobDescriptionAnalysisRequest(BaseModel):
    """Request to analyze job description"""
    job_description: str = Field(..., min_length=50, description="Complete job description text")
    target_role: Optional[str] = None


class ATSAnalysisRequest(BaseModel):
    """Full ATS analysis request"""
    resume_path: str = Field(..., description="Path to resume in Supabase storage")
    job_description: str = Field(..., min_length=50, description="Complete job description")
    target_role: Optional[str] = None


class SuggestionAcceptanceRequest(BaseModel):
    """Accept or reject a suggestion"""
    suggestion_id: UUID
    is_accepted: bool


class ResumeEditorUpdateRequest(BaseModel):
    """Update suggestion acceptance status"""
    suggestions: List[SuggestionAcceptanceRequest]


class DownloadCorrectedResumeRequest(BaseModel):
    """Request to download corrected resume"""
    format: str = Field(..., description="pdf or docx")
    analysis_id: UUID


class JobDescriptionExtractionResponse(BaseModel):
    """Extracted keywords and requirements from job description"""
    required_skills: List[str]
    required_experience: Optional[str]
    education_level: Optional[str]
    key_responsibilities: List[str]
    keywords: List[str]


class AnalysisHistoryResponse(BaseModel):
    """History entry for previous analyses"""
    analysis_id: UUID
    target_role: str
    ats_compatibility_score: float
    job_match_score: float
    created_at: datetime
    
    model_config = {"from_attributes": True}
