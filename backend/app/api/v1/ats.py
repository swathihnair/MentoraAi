"""ATS Resume Analysis API Endpoints"""

import logging
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import time
from uuid import uuid4

from app.core.security import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.ats_analysis import ATSAnalysis, ATSSuggestion
from app.schemas.ats import (
    ATSAnalysisResponse, ATSSuggestionResponse, ATSAnalysisRequest,
    JobDescriptionAnalysisRequest, SuggestionAcceptanceRequest,
    ResumeEditorUpdateRequest, ATSScoreResponse, KeywordMatchResponse,
    FormattingIssueResponse, AnalysisHistoryResponse,
    JobDescriptionExtractionResponse, CorrectedResumeResponse
)
from app.services.ats_service_v2 import ATSServiceV2
from app.services.ats_service import ATSService
from app.services.text_extraction_service import TextExtractionService
from app.services.supabase_service import SupabaseService

logger = logging.getLogger(__name__)
router = APIRouter()

# Constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.doc', '.txt'}
RESUME_BUCKET = "resumes"
CORRECTED_BUCKET = "corrected-resumes"


class ATSAnalyzeRequest(BaseModel):
    resume_path: str
    job_description: str
    target_role: Optional[str] = None


class ATSUploadResponse(BaseModel):
    file_path: str
    file_name: str
    text_preview: str
    text_length: int


@router.post("/extract-jd")
async def extract_job_description(
    request: JobDescriptionAnalysisRequest,
    current_user: User = Depends(get_current_user)
) -> JobDescriptionExtractionResponse:
    """
    Extract structured data from job description
    
    Args:
        request: Job description text
        current_user: Authenticated user
        
    Returns:
        Extracted keywords, skills, and requirements
    """
    try:
        logger.info(f"Extracting JD data for user {current_user.id}")
        
        jd_data = ATSServiceV2.extract_job_description_data(request.job_description)
        
        return JobDescriptionExtractionResponse(
            required_skills=jd_data.get("required_skills", []),
            required_experience=jd_data.get("years_required"),
            education_level=jd_data.get("education_level", [])[0] if jd_data.get("education_level") else None,
            key_responsibilities=jd_data.get("key_responsibilities", []),
            keywords=jd_data.get("keywords", [])
        )
    except Exception as e:
        logger.error(f"Error extracting JD: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
) -> ATSUploadResponse:
    """
    Upload and extract resume text
    
    Args:
        file: Resume file (PDF, DOCX, DOC, TXT)
        current_user: Authenticated user
        
    Returns:
        File path, name, and text preview
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Check file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Read file contents
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
        # Save file temporarily
        temp_dir = Path(settings.UPLOAD_DIR)
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Use timestamp to ensure unique filename
        timestamp = int(time.time() * 1000)
        file_path = temp_dir / f"{current_user.id}_{timestamp}{file_ext}"
        
        with open(file_path, 'wb') as f:
            f.write(contents)
        
        # Extract text
        try:
            resume_text = TextExtractionService.extract_text(str(file_path))
        except Exception as e:
            # Clean up file if extraction fails
            file_path.unlink(missing_ok=True)
            logger.error(f"Text extraction failed: {str(e)}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to extract text from resume: {str(e)}"
            )
        
        # Validate extracted text
        if not TextExtractionService.validate_resume_text(resume_text):
            file_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=400,
                detail="Resume appears to be empty or unreadable"
            )
        
        # Upload to Supabase if configured
        supabase_path = None
        try:
            if hasattr(settings, 'SUPABASE_URL') and settings.SUPABASE_URL:
                # Try to upload to Supabase
                from app.services.supabase_service import SupabaseService
                supabase_path = SupabaseService.upload_file(
                    bucket=RESUME_BUCKET,
                    file_path=str(file_path),
                    destination=f"{current_user.id}/{file.filename}"
                )
                # Clean up local file if uploaded
                if supabase_path:
                    file_path.unlink(missing_ok=True)
                    file_path_str = supabase_path
        except Exception as e:
            logger.warning(f"Supabase upload failed: {str(e)}")
            # Continue with local file if Supabase fails
            file_path_str = str(file_path)
        
        file_path_str = supabase_path or str(file_path)
        
        logger.info(f"Resume uploaded for user {current_user.id}: {file.filename} ({len(resume_text)} chars)")
        
        return ATSUploadResponse(
            file_path=file_path_str,
            file_name=file.filename,
            text_preview=resume_text[:300],
            text_length=len(resume_text)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/analyze")
async def perform_ats_analysis(
    request: ATSAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> ATSAnalysisResponse:
    """
    Perform complete ATS analysis on resume vs job description
    
    Args:
        request: Analysis request with resume_path, job_description, target_role
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Complete ATS analysis with scores and recommendations
    """
    try:
        logger.info(f"Starting ATS analysis for user {current_user.id}")
        
        # Validate inputs
        if not request.resume_path or not request.job_description:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="resume_path and job_description are required"
            )
        
        # Extract text from resume file
        try:
            clean_resume = TextExtractionService.extract_text(request.resume_path)
        except Exception as e:
            logger.error(f"Failed to extract resume text: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to process resume: {str(e)}"
            )
        
        # Validate extracted content
        if not TextExtractionService.validate_resume_text(clean_resume):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Resume text is empty or insufficient"
            )
        
        # Extract JD data
        jd_data = ATSServiceV2.extract_job_description_data(request.job_description)
        
        # Calculate ATS scores
        scores = ATSServiceV2.calculate_ats_scores(clean_resume, request.job_description, jd_data)
        
        # Find keywords and skills matches with evidence
        required_keywords = jd_data.get("keywords", [])
        found_keywords, keyword_evidence = ATSServiceV2.find_matching_keywords(clean_resume, required_keywords)
        missing_keywords = [kw for kw in required_keywords if kw not in found_keywords]
        
        required_skills = jd_data.get("required_skills", [])
        found_skills, skills_evidence = ATSServiceV2.find_matching_keywords(clean_resume, required_skills)
        missing_skills = [sk for sk in required_skills if sk not in found_skills]
        
        # Find formatting issues
        formatting_issues = ATSServiceV2.find_formatting_issues(clean_resume)
        
        # Prepare analysis data
        analysis_data = {
            "jd_data": jd_data,
            "scores": scores,
            "keyword_match": {
                "found_keywords": found_keywords,
                "missing_keywords": missing_keywords,
                "found_skills": found_skills,
                "missing_skills": missing_skills
            },
            "keyword_evidence": keyword_evidence,
            "skills_evidence": skills_evidence
        }
        
        # Save analysis to database
        analysis = ATSAnalysis(
            id=uuid4(),
            user_id=current_user.id,
            original_resume_path=request.resume_path,
            job_description=request.job_description,
            target_role=request.target_role,
            ats_compatibility_score=scores.get("ats_compatibility_score"),
            job_match_score=scores.get("job_match_score"),
            technical_skills_match=scores.get("technical_skills_match"),
            experience_relevance=scores.get("experience_relevance"),
            education_relevance=scores.get("education_relevance"),
            missing_keywords=missing_keywords,
            found_keywords=found_keywords,
            missing_skills=missing_skills,
            found_skills=found_skills,
            formatting_issues=formatting_issues,
            analysis_data=analysis_data
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        logger.info(f"ATS analysis completed for user {current_user.id}: {analysis.id}")
        
        return ATSAnalysisResponse(
            analysis_id=analysis.id,
            scores=ATSScoreResponse(**scores),
            keyword_match=KeywordMatchResponse(
                missing_keywords=missing_keywords[:10],
                found_keywords=found_keywords[:10],
                missing_skills=missing_skills[:5],
                found_skills=found_skills[:5]
            ),
            formatting_issues=[FormattingIssueResponse(**issue) for issue in formatting_issues],
            overall_assessment=f"Your resume has a {scores['ats_compatibility_score']:.0f}% ATS compatibility score. "
                             f"The job description match is {scores['job_match_score']:.0f}%.",
            created_at=analysis.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing ATS analysis: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/suggestions/{analysis_id}")
async def generate_suggestions(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> List[ATSSuggestionResponse]:
    """
    Generate AI-powered improvement suggestions for resume
    
    Args:
        analysis_id: ID of the analysis
        current_user: Authenticated user
        db: Database session
        
    Returns:
        List of improvement suggestions
    """
    try:
        logger.info(f"Generating suggestions for analysis {analysis_id}")
        
        # Convert string to UUID
        from uuid import UUID
        try:
            analysis_uuid = UUID(analysis_id)
        except:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid analysis ID format")
        
        # Get analysis
        analysis = db.query(ATSAnalysis).filter(
            ATSAnalysis.id == analysis_uuid,
            ATSAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
        
        # Extract resume text from stored path
        try:
            resume_text = TextExtractionService.extract_text(analysis.original_resume_path)
        except Exception as e:
            logger.warning(f"Could not re-extract resume: {str(e)}")
            resume_text = ""
        
        # Create intelligent suggestions based on missing skills and keywords
        suggestions_list = []
        
        # Suggest adding missing skills if they're relevant
        for skill in analysis.missing_skills[:3]:  # Top 3 missing skills
            suggestion = ATSSuggestion(
                id=uuid4(),
                analysis_id=analysis.id,
                section="technical_skills",
                priority="high" if len(analysis.missing_skills) > 5 else "medium",
                original_text="",
                suggested_text=f"Add or highlight {skill} in your technical skills section",
                reasoning=f"{skill} is required for this {analysis.target_role or 'role'} and is currently not mentioned in your resume",
                is_accepted=False
            )
            suggestions_list.append(suggestion)
        
        # Suggest improving missing keywords
        for keyword in analysis.missing_keywords[:2]:
            suggestion = ATSSuggestion(
                id=uuid4(),
                analysis_id=analysis.id,
                section="keywords",
                priority="medium",
                original_text="",
                suggested_text=f"Include '{keyword}' in your resume where relevant",
                reasoning=f"The job description emphasizes '{keyword}'. If you have experience with this, mention it explicitly.",
                is_accepted=False
            )
            suggestions_list.append(suggestion)
        
        # Suggest formatting improvements
        for formatting_issue in analysis.formatting_issues[:2]:
            suggestion = ATSSuggestion(
                id=uuid4(),
                analysis_id=analysis.id,
                section="formatting",
                priority="low" if formatting_issue.get("severity") == "low" else "medium",
                original_text="",
                suggested_text=formatting_issue.get("recommendation", "Improve resume formatting"),
                reasoning=f"Issue: {formatting_issue.get('issue', 'Formatting problem detected')}",
                is_accepted=False
            )
            suggestions_list.append(suggestion)
        
        # Save suggestions to database
        for sugg in suggestions_list:
            db.add(sugg)
        db.commit()
        
        # Refresh to get created_at timestamps
        for sugg in suggestions_list:
            db.refresh(sugg)
        
        logger.info(f"Generated {len(suggestions_list)} suggestions")
        
        return [ATSSuggestionResponse.from_orm(sugg) for sugg in suggestions_list]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating suggestions: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/suggestions/{analysis_id}")
async def get_suggestions(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> List[ATSSuggestionResponse]:
    """
    Get suggestions for an analysis
    
    Args:
        analysis_id: ID of the analysis
        current_user: Authenticated user
        db: Database session
        
    Returns:
        List of suggestions
    """
    try:
        from uuid import UUID
        try:
            analysis_uuid = UUID(analysis_id)
        except:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid analysis ID format")
        
        # Verify user owns this analysis
        analysis = db.query(ATSAnalysis).filter(
            ATSAnalysis.id == analysis_uuid,
            ATSAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
        
        suggestions = ATSService.get_suggestions(db, analysis.id)
        return [ATSSuggestionResponse.from_orm(sugg) for sugg in suggestions]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching suggestions: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/suggestions/{suggestion_id}")
async def update_suggestion_acceptance(
    suggestion_id: str,
    request: SuggestionAcceptanceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> ATSSuggestionResponse:
    """
    Accept or reject a suggestion
    
    Args:
        suggestion_id: ID of the suggestion
        request: Acceptance status
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Updated suggestion
    """
    try:
        from uuid import UUID
        try:
            suggestion_uuid = UUID(suggestion_id)
        except:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid suggestion ID format")
        
        # Get suggestion and verify user owns it
        suggestion = db.query(ATSSuggestion).filter(ATSSuggestion.id == suggestion_uuid).first()
        if not suggestion:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suggestion not found")
        
        # Verify user owns the analysis
        analysis = suggestion.analysis
        if analysis.user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")
        
        # Update suggestion
        updated = ATSService.update_suggestion_acceptance(db, suggestion.id, request.is_accepted)
        return ATSSuggestionResponse.from_orm(updated)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating suggestion: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/history")
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100)
) -> List[AnalysisHistoryResponse]:
    """
    Get user's previous analyses
    
    Args:
        current_user: Authenticated user
        db: Database session
        limit: Number of results
        
    Returns:
        List of previous analyses
    """
    try:
        analyses = db.query(ATSAnalysis)\
            .filter(ATSAnalysis.user_id == current_user.id)\
            .order_by(ATSAnalysis.created_at.desc())\
            .limit(limit)\
            .all()
        
        return [
            AnalysisHistoryResponse(
                analysis_id=a.id,
                target_role=a.target_role or "Unknown",
                ats_compatibility_score=a.ats_compatibility_score,
                job_match_score=a.job_match_score,
                created_at=a.created_at
            )
            for a in analyses
        ]
    except Exception as e:
        logger.error(f"Error fetching history: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{analysis_id}")
async def get_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> ATSAnalysisResponse:
    """
    Get a specific analysis
    
    Args:
        analysis_id: ID of the analysis
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Analysis details
    """
    try:
        from uuid import UUID
        try:
            analysis_uuid = UUID(analysis_id)
        except:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid analysis ID format")
        
        analysis = db.query(ATSAnalysis).filter(
            ATSAnalysis.id == analysis_uuid,
            ATSAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
        
        formatting_issues = analysis.formatting_issues or []
        
        return ATSAnalysisResponse(
            analysis_id=analysis.id,
            scores=ATSScoreResponse(
                ats_compatibility_score=analysis.ats_compatibility_score,
                job_match_score=analysis.job_match_score,
                technical_skills_match=analysis.technical_skills_match,
                experience_relevance=analysis.experience_relevance,
                education_relevance=analysis.education_relevance
            ),
            keyword_match=KeywordMatchResponse(
                missing_keywords=analysis.missing_keywords[:10],
                found_keywords=analysis.found_keywords[:10],
                missing_skills=analysis.missing_skills[:5],
                found_skills=analysis.found_skills[:5]
            ),
            formatting_issues=[FormattingIssueResponse(**issue) for issue in formatting_issues],
            overall_assessment=f"ATS Compatibility: {analysis.ats_compatibility_score:.0f}% | "
                             f"Job Match: {analysis.job_match_score:.0f}%",
            created_at=analysis.created_at
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching analysis: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
