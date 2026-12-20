"""
LeetCode Profile Analysis API Endpoints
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
from app.models.coding import (
    LeetCodeProfile, LeetCodeStatistics, LeetCodeTopicStats,
    LeetCodeSubmission, LeetCodeAssessment, LeetCodeRoadmap
)
from app.services.leetcode_service import LeetCodeService
from app.services.leetcode_analytics import LeetCodeAnalytics
from app.services.leetcode_roadmap import LeetCodeRoadmapGenerator

logger = logging.getLogger(__name__)
router = APIRouter()


# ===== REQUEST/RESPONSE MODELS =====

class ConnectLeetCodeRequest(BaseModel):
    username: str


class LeetCodeProfileResponse(BaseModel):
    id: UUID
    leetcode_username: str
    profile_url: str
    real_name: Optional[str] = None
    avatar_url: Optional[str] = None
    ranking: Optional[int] = None
    reputation: Optional[int] = None
    is_connected: bool
    sync_status: str
    last_synced_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class LeetCodeStatisticsResponse(BaseModel):
    total_solved: int
    easy_solved: int
    medium_solved: int
    hard_solved: int
    easy_total: Optional[int] = None
    medium_total: Optional[int] = None
    hard_total: Optional[int] = None
    contest_rating: Optional[float] = None
    contest_ranking: Optional[int] = None
    contests_attended: int
    
    class Config:
        from_attributes = True


class TopicStatsResponse(BaseModel):
    topic_name: str
    solved_count: int
    easy_count: int
    medium_count: int
    hard_count: int
    assessment_status: Optional[str] = None
    assessment_reason: Optional[str] = None
    
    class Config:
        from_attributes = True


class AssessmentResponse(BaseModel):
    overall_summary: str
    coding_level: str
    placement_readiness: str
    strengths: List[dict]
    weaknesses: List[dict]
    recommendations: List[dict]
    consistency_score: float
    difficulty_balance_score: float
    topic_coverage_score: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class RoadmapProgressUpdate(BaseModel):
    problem_id: str
    completed: bool


# ===== ENDPOINTS =====

@router.post("/connect", status_code=status.HTTP_201_CREATED)
async def connect_leetcode_profile(
    request: ConnectLeetCodeRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Connect user's LeetCode profile
    """
    try:
        result = LeetCodeService.connect_profile(
            db,
            current_user.id,
            request.username
        )
        
        if not result['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
        
        # Start background sync
        background_tasks.add_task(
            LeetCodeService.sync_statistics,
            db,
            current_user.id
        )
        
        return {
            "message": "Profile connected successfully",
            "profile": LeetCodeProfileResponse.from_orm(result['profile'])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error connecting LeetCode profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to connect profile"
        )


@router.get("/profile")
async def get_leetcode_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get connected LeetCode profile
    """
    profile = db.query(LeetCodeProfile).filter(
        LeetCodeProfile.user_id == current_user.id,
        LeetCodeProfile.is_connected == True
    ).first()
    
    if not profile:
        return {"connected": False}
    
    return {
        "connected": True,
        "profile": LeetCodeProfileResponse.from_orm(profile)
    }


@router.get("/statistics")
async def get_leetcode_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get LeetCode statistics
    """
    statistics = db.query(LeetCodeStatistics).filter(
        LeetCodeStatistics.user_id == current_user.id
    ).first()
    
    if not statistics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No statistics found. Please sync your profile first."
        )
    
    return LeetCodeStatisticsResponse.from_orm(statistics)


@router.get("/topics")
async def get_topic_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get topic-wise statistics
    """
    topics = db.query(LeetCodeTopicStats).filter(
        LeetCodeTopicStats.user_id == current_user.id
    ).order_by(LeetCodeTopicStats.solved_count.desc()).all()
    
    return {
        "topics": [TopicStatsResponse.from_orm(topic) for topic in topics]
    }


@router.post("/sync")
async def sync_leetcode_profile(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually trigger profile synchronization
    """
    profile = db.query(LeetCodeProfile).filter(
        LeetCodeProfile.user_id == current_user.id,
        LeetCodeProfile.is_connected == True
    ).first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No connected profile found"
        )
    
    # Check if already syncing
    if profile.sync_status == "syncing":
        return {
            "message": "Sync already in progress",
            "status": "syncing"
        }
    
    # Start background sync
    background_tasks.add_task(
        LeetCodeService.sync_statistics,
        db,
        current_user.id
    )
    
    return {
        "message": "Sync started",
        "status": "syncing"
    }


@router.post("/analyze")
async def analyze_coding_performance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered coding assessment
    """
    # Check if profile exists
    statistics = db.query(LeetCodeStatistics).filter(
        LeetCodeStatistics.user_id == current_user.id
    ).first()
    
    if not statistics or statistics.total_solved == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient data for analysis. Please sync your profile first."
        )
    
    # Generate assessment
    assessment = LeetCodeAnalytics.generate_assessment(db, current_user.id)
    
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate assessment"
        )
    
    return AssessmentResponse.from_orm(assessment)


@router.get("/assessment")
async def get_latest_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get latest coding assessment
    """
    assessment = db.query(LeetCodeAssessment).filter(
        LeetCodeAssessment.user_id == current_user.id
    ).order_by(LeetCodeAssessment.created_at.desc()).first()
    
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No assessment found. Please run analysis first."
        )
    
    return AssessmentResponse.from_orm(assessment)


@router.post("/roadmap/generate")
async def generate_coding_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate personalized coding roadmap
    """
    # Check if assessment exists
    assessment = db.query(LeetCodeAssessment).filter(
        LeetCodeAssessment.user_id == current_user.id
    ).order_by(LeetCodeAssessment.created_at.desc()).first()
    
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please run analysis first before generating roadmap"
        )
    
    # Generate roadmap
    roadmap = LeetCodeRoadmapGenerator.generate_roadmap(
        db,
        current_user.id,
        assessment
    )
    
    if not roadmap:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate roadmap"
        )
    
    return {
        "message": "Roadmap generated successfully",
        "roadmap_id": str(roadmap.id),
        "roadmap": roadmap.roadmap_data
    }


@router.get("/roadmap")
async def get_active_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get active coding roadmap
    """
    roadmap = db.query(LeetCodeRoadmap).filter(
        LeetCodeRoadmap.user_id == current_user.id,
        LeetCodeRoadmap.is_active == True
    ).order_by(LeetCodeRoadmap.created_at.desc()).first()
    
    if not roadmap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active roadmap found"
        )
    
    return {
        "roadmap_id": str(roadmap.id),
        "title": roadmap.title,
        "roadmap_data": roadmap.roadmap_data,
        "progress_data": roadmap.progress_data,
        "total_problems": roadmap.total_problems,
        "completed_problems": roadmap.completed_problems,
        "current_week": roadmap.current_week,
        "created_at": roadmap.created_at.isoformat()
    }


@router.patch("/roadmap/progress")
async def update_roadmap_progress(
    update: RoadmapProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update problem completion status in roadmap
    """
    roadmap = db.query(LeetCodeRoadmap).filter(
        LeetCodeRoadmap.user_id == current_user.id,
        LeetCodeRoadmap.is_active == True
    ).first()
    
    if not roadmap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active roadmap found"
        )
    
    # Update progress
    progress_data = roadmap.progress_data or {}
    progress_data[update.problem_id] = {
        "completed": update.completed,
        "completed_at": datetime.utcnow().isoformat() if update.completed else None
    }
    
    roadmap.progress_data = progress_data
    
    # Recalculate completed count
    completed_count = sum(1 for p in progress_data.values() if p.get('completed'))
    roadmap.completed_problems = completed_count
    
    db.commit()
    
    return {
        "message": "Progress updated",
        "completed_problems": completed_count,
        "total_problems": roadmap.total_problems
    }


@router.delete("/disconnect")
async def disconnect_leetcode_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Disconnect LeetCode profile
    """
    result = LeetCodeService.disconnect_profile(db, current_user.id)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result['error']
        )
    
    return {"message": "Profile disconnected successfully"}


@router.get("/summary")
async def get_complete_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get complete profile summary (auto-fetch on page load)
    """
    summary = LeetCodeService.get_profile_summary(db, current_user.id)
    
    if not summary:
        return {
            "connected": False,
            "message": "No LeetCode profile connected"
        }
    
    # Get assessment if exists
    assessment = db.query(LeetCodeAssessment).filter(
        LeetCodeAssessment.user_id == current_user.id
    ).order_by(LeetCodeAssessment.created_at.desc()).first()
    
    # Get roadmap if exists
    roadmap = db.query(LeetCodeRoadmap).filter(
        LeetCodeRoadmap.user_id == current_user.id,
        LeetCodeRoadmap.is_active == True
    ).order_by(LeetCodeRoadmap.created_at.desc()).first()
    
    return {
        "connected": True,
        "profile": LeetCodeProfileResponse.from_orm(summary['profile']),
        "statistics": LeetCodeStatisticsResponse.from_orm(summary['statistics']) if summary['statistics'] else None,
        "topics": [TopicStatsResponse.from_orm(t) for t in summary['topics']],
        "assessment": AssessmentResponse.from_orm(assessment) if assessment else None,
        "has_roadmap": roadmap is not None,
        "roadmap_progress": {
            "completed": roadmap.completed_problems,
            "total": roadmap.total_problems
        } if roadmap else None
    }
