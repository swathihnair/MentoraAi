"""
Career Readiness API Endpoints
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.career import CareerReadinessProfile, GitHubAnalysis, ImprovementRoadmap
from app.services.github_service import GitHubService
from app.services.career_readiness_engine import CareerReadinessEngine
from app.services.improvement_roadmap_generator import ImprovementRoadmapGenerator

logger = logging.getLogger(__name__)
router = APIRouter()


# ===== REQUEST/RESPONSE MODELS =====

class ConnectGitHubRequest(BaseModel):
    github_username: str


class UpdateRoleRequest(BaseModel):
    dream_role: str


class GitHubAnalysisResponse(BaseModel):
    github_username: str
    profile_url: Optional[str]
    public_repos: int
    original_repos: int
    total_stars: int
    language_distribution: dict
    primary_language: Optional[str]
    total_languages: int
    documentation_score: float
    is_active: bool
    last_synced_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class CareerReadinessResponse(BaseModel):
    overall_score: float
    leetcode_score: float
    github_score: float
    readiness_level: str
    dream_role: str
    last_analyzed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ===== GITHUB ENDPOINTS =====

@router.post("/github/connect", status_code=status.HTTP_201_CREATED)
async def connect_github_profile(
    request: ConnectGitHubRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Connect and analyze GitHub profile
    """
    try:
        result = GitHubService.connect_and_analyze(
            db,
            current_user.id,
            request.github_username
        )
        
        if not result['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
        
        return {
            "message": "GitHub profile connected and analyzed successfully",
            "analysis": GitHubAnalysisResponse.from_orm(result['analysis'])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error connecting GitHub profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to connect GitHub profile"
        )


@router.get("/github/profile")
async def get_github_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get connected GitHub profile analysis
    """
    analysis = GitHubService.get_analysis(db, current_user.id)
    
    if not analysis:
        return {"connected": False}
    
    return {
        "connected": True,
        "analysis": GitHubAnalysisResponse.from_orm(analysis)
    }


@router.post("/github/sync")
async def sync_github_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Refresh GitHub profile analysis
    """
    analysis = GitHubService.get_analysis(db, current_user.id)
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No GitHub profile connected"
        )
    
    # Re-analyze with existing username
    result = GitHubService.connect_and_analyze(
        db,
        current_user.id,
        analysis.github_username
    )
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['error']
        )
    
    return {
        "message": "GitHub profile synced successfully",
        "analysis": GitHubAnalysisResponse.from_orm(result['analysis'])
    }


@router.delete("/github/disconnect")
async def disconnect_github_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Disconnect GitHub profile
    """
    success = GitHubService.disconnect_profile(db, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No GitHub profile connected"
        )
    
    return {"message": "GitHub profile disconnected successfully"}


# ===== CAREER READINESS ENDPOINTS =====

@router.post("/analyze")
async def analyze_career_readiness(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Run complete career readiness analysis
    """
    # Check if user has dream_role set
    # For now, default to software-engineer if not set
    dream_role = getattr(current_user, 'dream_role', 'software-engineer')
    
    # Check if profile exists, use existing dream_role
    existing_profile = db.query(CareerReadinessProfile).filter(
        CareerReadinessProfile.user_id == current_user.id
    ).first()
    
    if existing_profile:
        dream_role = existing_profile.dream_role
    
    try:
        # Calculate readiness
        result = CareerReadinessEngine.calculate_overall_readiness(
            db,
            current_user.id,
            dream_role
        )
        
        if not result['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
        
        # Generate roadmap
        roadmap_result = ImprovementRoadmapGenerator.generate_roadmap(
            db,
            current_user.id,
            result
        )
        
        return {
            "message": "Career readiness analysis completed",
            "readiness": {
                "overall_score": result['overall_score'],
                "leetcode_score": result['leetcode_score'],
                "github_score": result['github_score'],
                "readiness_level": result['readiness_level'],
                "role_display_name": result['role_display_name']
            },
            "details": result['details'],
            "roadmap_generated": roadmap_result['success']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing career readiness: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze career readiness: {str(e)}"
        )


@router.get("/readiness")
async def get_career_readiness(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current career readiness profile
    """
    profile = db.query(CareerReadinessProfile).filter(
        CareerReadinessProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No career readiness analysis found. Please run analysis first."
        )
    
    # Get role display name
    role_requirements = CareerReadinessEngine.get_role_requirements(profile.dream_role)
    role_display_name = role_requirements['display_name'] if role_requirements else profile.dream_role
    
    return {
        "overall_score": profile.overall_readiness_score,
        "leetcode_score": profile.leetcode_readiness_score,
        "github_score": profile.github_readiness_score,
        "readiness_level": profile.readiness_level,
        "dream_role": profile.dream_role,
        "role_display_name": role_display_name,
        "last_analyzed_at": profile.last_analyzed_at,
        "analysis_count": profile.analysis_count
    }


@router.get("/roadmap")
async def get_improvement_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized improvement roadmap
    """
    roadmap = ImprovementRoadmapGenerator.get_roadmap(db, current_user.id)
    
    if not roadmap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No improvement roadmap found. Please run analysis first."
        )
    
    return {
        "target_role": roadmap.target_role,
        "current_score": roadmap.current_readiness_score,
        "target_score": roadmap.target_readiness_score,
        "skill_gaps": roadmap.skill_gaps,
        "strengths": roadmap.strength_areas,
        "missing_languages": roadmap.missing_languages,
        "weak_languages": roadmap.weak_languages,
        "weak_dsa_topics": roadmap.weak_dsa_topics,
        "missing_dsa_topics": roadmap.missing_dsa_topics,
        "github_recommendations": roadmap.github_recommendations,
        "immediate_actions": roadmap.immediate_actions,
        "short_term_actions": roadmap.short_term_actions,
        "long_term_actions": roadmap.long_term_actions,
        "overall_summary": roadmap.overall_summary,
        "estimated_weeks": roadmap.estimated_weeks,
        "weekly_hours_required": roadmap.weekly_hours_required,
        "created_at": roadmap.created_at
    }


@router.put("/role")
async def update_dream_role(
    request: UpdateRoleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update dream role and trigger re-analysis
    """
    # Validate role
    role_requirements = CareerReadinessEngine.get_role_requirements(request.dream_role)
    
    if not role_requirements:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role: {request.dream_role}"
        )
    
    # Update or create profile
    profile = db.query(CareerReadinessProfile).filter(
        CareerReadinessProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        profile = CareerReadinessProfile(
            user_id=current_user.id,
            dream_role=request.dream_role
        )
        db.add(profile)
    else:
        profile.dream_role = request.dream_role
    
    db.commit()
    
    return {
        "message": "Dream role updated successfully",
        "dream_role": request.dream_role,
        "role_display_name": role_requirements['display_name']
    }


@router.get("/roles")
async def get_available_roles():
    """
    Get list of available career roles
    """
    roles = CareerReadinessEngine.get_available_roles()
    return {"roles": roles}


@router.get("/summary")
async def get_complete_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get complete career readiness summary
    """
    # Get profile
    profile = db.query(CareerReadinessProfile).filter(
        CareerReadinessProfile.user_id == current_user.id
    ).first()
    
    # Get GitHub analysis
    github = GitHubService.get_analysis(db, current_user.id)
    
    # Get roadmap
    roadmap = ImprovementRoadmapGenerator.get_roadmap(db, current_user.id)
    
    # Get role info
    role_requirements = None
    role_display_name = None
    if profile:
        role_requirements = CareerReadinessEngine.get_role_requirements(profile.dream_role)
        role_display_name = role_requirements['display_name'] if role_requirements else profile.dream_role
    
    return {
        "has_profile": profile is not None,
        "has_github": github is not None,
        "has_roadmap": roadmap is not None,
        "readiness": {
            "overall_score": profile.overall_readiness_score if profile else 0,
            "leetcode_score": profile.leetcode_readiness_score if profile else 0,
            "github_score": profile.github_readiness_score if profile else 0,
            "readiness_level": profile.readiness_level if profile else "not_ready",
            "dream_role": profile.dream_role if profile else "software-engineer",
            "role_display_name": role_display_name,
            "last_analyzed_at": profile.last_analyzed_at if profile else None
        } if profile else None,
        "github": GitHubAnalysisResponse.from_orm(github) if github else None,
        "roadmap_summary": {
            "estimated_weeks": roadmap.estimated_weeks,
            "immediate_actions_count": len(roadmap.immediate_actions or []),
            "total_skill_gaps": len(roadmap.skill_gaps or [])
        } if roadmap else None
    }
