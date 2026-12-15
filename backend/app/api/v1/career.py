from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.career import Certificate, Interview, CareerRecommendation
from app.models.resume import Resume, ResumeAnalysis
from app.schemas.career import (
    CertificateCreate,
    CertificateResponse,
    InterviewCreate,
    InterviewResponse,
    CareerRecommendationResponse
)

router = APIRouter()


# ===== CERTIFICATES =====

@router.post("/certificates", response_model=CertificateResponse)
def add_certificate(
    cert: CertificateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a certificate"""
    db_cert = Certificate(
        user_id=current_user.id,
        **cert.model_dump()
    )
    db.add(db_cert)
    db.commit()
    db.refresh(db_cert)
    return CertificateResponse.model_validate(db_cert)


@router.get("/certificates", response_model=List[CertificateResponse])
def get_certificates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all certificates"""
    certs = db.query(Certificate).filter(Certificate.user_id == current_user.id).all()
    return [CertificateResponse.model_validate(c) for c in certs]


@router.delete("/certificates/{cert_id}")
def delete_certificate(
    cert_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete certificate"""
    cert = db.query(Certificate).filter(
        Certificate.id == cert_id,
        Certificate.user_id == current_user.id
    ).first()
    
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    db.delete(cert)
    db.commit()
    return {"message": "Certificate deleted"}


# ===== INTERVIEWS =====

@router.post("/interviews", response_model=InterviewResponse)
def create_interview(
    interview: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create an interview session"""
    db_interview = Interview(
        user_id=current_user.id,
        **interview.model_dump()
    )
    db.add(db_interview)
    db.commit()
    db.refresh(db_interview)
    return InterviewResponse.model_validate(db_interview)


@router.get("/interviews", response_model=List[InterviewResponse])
def get_interviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    interview_type: str = None
):
    """Get interviews (optionally filtered by type)"""
    query = db.query(Interview).filter(Interview.user_id == current_user.id)
    
    if interview_type:
        query = query.filter(Interview.interview_type == interview_type)
    
    interviews = query.all()
    return [InterviewResponse.model_validate(i) for i in interviews]


@router.get("/interviews/{interview_id}", response_model=InterviewResponse)
def get_interview(
    interview_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific interview"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    return InterviewResponse.model_validate(interview)


# ===== RECOMMENDATIONS =====

@router.get("/recommendations", response_model=List[CareerRecommendationResponse])
def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    rec_type: str = None,
    limit: int = 20
):
    """Get career recommendations"""
    query = db.query(CareerRecommendation).filter(
        CareerRecommendation.user_id == current_user.id
    )
    
    if rec_type:
        query = query.filter(CareerRecommendation.recommendation_type == rec_type)
    
    recommendations = query.order_by(
        CareerRecommendation.relevance_score.desc()
    ).limit(limit).all()
    
    return [CareerRecommendationResponse.model_validate(r) for r in recommendations]


@router.post("/recommendations/{rec_id}/status")
def update_recommendation_status(
    rec_id: UUID,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update recommendation status (viewed, saved, applied, dismissed)"""
    recommendation = db.query(CareerRecommendation).filter(
        CareerRecommendation.id == rec_id,
        CareerRecommendation.user_id == current_user.id
    ).first()
    
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    recommendation.status = status
    db.commit()
    
    return {"message": f"Status updated to {status}"}


# ===== RESUME ANALYSIS =====

@router.get("/resumes", response_model=List)
def get_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all resumes"""
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return resumes


@router.post("/resumes/analyze")
def analyze_resume(
    resume_id: UUID,
    job_description: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze resume for ATS compatibility"""
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Placeholder analysis logic
    analysis = ResumeAnalysis(
        resume_id=resume_id,
        target_role="Software Engineer",
        job_description=job_description,
        ats_score=75.5,
        overall_score=78.0,
        strengths=["Clear structure", "Good technical skills"],
        weaknesses=["Missing metrics", "Weak action verbs"],
        recommendations=["Add more quantifiable achievements", "Include metrics"],
        missing_skills=["Cloud deployment", "Docker"],
        keyword_match={"Python": "matched", "React": "missing"}
    )
    
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    
    return {
        "ats_score": analysis.ats_score,
        "overall_score": analysis.overall_score,
        "strengths": analysis.strengths,
        "weaknesses": analysis.weaknesses,
        "recommendations": analysis.recommendations,
        "missing_skills": analysis.missing_skills
    }


# ===== SKILL GAP ANALYSIS =====

@router.post("/skill-gap-analysis")
def analyze_skill_gap(
    target_role: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze skill gaps for a target role"""
    from app.models.coding import Skill
    
    # Get user's current skills
    user_skills = db.query(Skill).filter(Skill.user_id == current_user.id).all()
    user_skill_names = {s.name.lower() for s in user_skills}
    
    # Define role requirements (simplified)
    role_requirements = {
        "Software Engineer": ["Python", "JavaScript", "SQL", "Git", "API Design"],
        "Data Scientist": ["Python", "SQL", "Machine Learning", "Statistics", "Tableau"],
        "DevOps Engineer": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux"],
        "Product Manager": ["Communication", "Analytics", "Market Research", "Roadmapping"],
    }
    
    required_skills = role_requirements.get(target_role, [])
    missing_skills = [s for s in required_skills if s.lower() not in user_skill_names]
    acquired_skills = [s for s in required_skills if s.lower() in user_skill_names]
    
    readiness_score = round((len(acquired_skills) / len(required_skills) * 100) if required_skills else 0, 1)
    
    return {
        "target_role": target_role,
        "acquired_skills": acquired_skills,
        "missing_skills": missing_skills,
        "readiness_score": readiness_score,
        "recommendations": [f"Learn {skill}" for skill in missing_skills]
    }


# ===== PLACEMENT READINESS =====

@router.get("/placement-readiness-score")
def get_placement_readiness(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculate overall placement readiness score"""
    from app.models.coding import Skill
    
    skills = db.query(Skill).filter(Skill.user_id == current_user.id).count()
    certificates = db.query(Certificate).filter(Certificate.user_id == current_user.id).count()
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).count()
    interviews = db.query(Interview).filter(Interview.user_id == current_user.id).count()
    
    # Calculate score components
    skills_score = min(skills * 5, 25)  # Max 25
    certs_score = min(certificates * 10, 20)  # Max 20
    resume_score = 20 if resumes > 0 else 0  # Max 20
    interview_score = min(interviews * 5, 35)  # Max 35
    
    total_score = skills_score + certs_score + resume_score + interview_score
    
    return {
        "overall_readiness_score": total_score,
        "skills_score": skills_score,
        "certificates_score": certs_score,
        "resume_score": resume_score,
        "interview_practice_score": interview_score,
        "next_steps": get_next_steps_for_placement(total_score)
    }


def get_next_steps_for_placement(score: float) -> List[str]:
    """Get recommendations based on readiness score"""
    if score < 30:
        return ["Build core skills", "Create a resume", "Get first certificate"]
    elif score < 50:
        return ["Add more skills", "Practice interviews", "Build projects"]
    elif score < 70:
        return ["Practice technical interviews", "Improve resume", "Target specific companies"]
    else:
        return ["Network with companies", "Apply to jobs", "Negotiate offers"]
