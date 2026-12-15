from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict
from uuid import UUID
from datetime import datetime
import logging

from app.core.security import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.coding import (
    CodingActivity, Skill, CodeforcesProfile, CodeforcesSubmission,
    GitHubProfile, GitHubRepository, ProblemTopic, TopicPerformance,
    CodingRoadmap, RoadmapPhase, RoadmapProgress
)
from app.schemas.coding import (
    CodingActivityCreate, CodingActivityResponse, SkillCreate, SkillResponse,
    CodingStatsResponse, CodeforcesProfileResponse, GitHubProfileResponse,
    CodingRoadmapResponse, RoadmapPhaseResponse, TopicPerformanceResponse,
    ProblemTopicResponse, RoadmapProgressResponse, CodingOverviewResponse
)
from app.services import (
    CodeforcesService, GitHubAPIService, GitHubOAuthService,
    RoadmapGenerationService, CodeforcesAPIError, GitHubAPIError
)

logger = logging.getLogger(__name__)
router = APIRouter()

# ===== CODING ACTIVITIES (Manual tracking) =====

@router.post("/activities", response_model=CodingActivityResponse)
def create_coding_activity(
    activity: CodingActivityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new coding activity/problem (manual entry)"""
    db_activity = CodingActivity(
        user_id=current_user.id,
        **activity.model_dump()
    )
    db.add(db_activity)
    db.commit()
    db.refresh(db_activity)
    return CodingActivityResponse.model_validate(db_activity)


@router.get("/activities", response_model=List[CodingActivityResponse])
def get_coding_activities(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all manually added coding activities"""
    activities = db.query(CodingActivity).filter(
        CodingActivity.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return [CodingActivityResponse.model_validate(a) for a in activities]


@router.delete("/activities/{activity_id}")
def delete_coding_activity(
    activity_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a coding activity"""
    activity = db.query(CodingActivity).filter(
        CodingActivity.id == activity_id,
        CodingActivity.user_id == current_user.id
    ).first()
    
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    db.delete(activity)
    db.commit()
    return {"message": "Activity deleted successfully"}


# ===== CODEFORCES INTEGRATION =====

@router.post("/codeforces/connect", response_model=CodeforcesProfileResponse)
def connect_codeforces(
    handle: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Connect a Codeforces account and fetch profile"""
    try:
        # Check if already connected
        existing = db.query(CodeforcesProfile).filter(
            CodeforcesProfile.user_id == current_user.id
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Codeforces account already connected"
            )
        
        # Fetch profile from Codeforces API
        logger.info(f"Fetching Codeforces profile for handle: {handle}")
        profile_data = CodeforcesService.get_user_info_sync(handle)
        
        # Create profile record
        cf_profile = CodeforcesProfile(
            user_id=current_user.id,
            codeforces_handle=profile_data.get("handle"),
            codeforces_id=profile_data.get("id"),
            rating=profile_data.get("rating", 0),
            max_rating=profile_data.get("maxRating", 0),
            rank=profile_data.get("rank"),
            max_rank=profile_data.get("maxRank"),
            avatar_url=profile_data.get("avatar"),
            organization=profile_data.get("organization"),
            city=profile_data.get("city"),
            country=profile_data.get("country"),
            last_synced=datetime.utcnow(),
            is_connected=True
        )
        
        db.add(cf_profile)
        db.commit()
        db.refresh(cf_profile)
        
        # Trigger sync of submissions
        sync_codeforces_submissions(current_user.id, db)
        
        return CodeforcesProfileResponse.model_validate(cf_profile)
    
    except CodeforcesAPIError as e:
        logger.error(f"Codeforces API error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Codeforces error: {str(e)}")
    except Exception as e:
        logger.error(f"Error connecting Codeforces: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to connect Codeforces account")


@router.get("/codeforces/profile", response_model=CodeforcesProfileResponse)
def get_codeforces_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get connected Codeforces profile"""
    profile = db.query(CodeforcesProfile).filter(
        CodeforcesProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Codeforces not connected")
    
    return CodeforcesProfileResponse.model_validate(profile)


@router.post("/codeforces/sync")
def sync_codeforces_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sync Codeforces submissions and update proficiency"""
    try:
        profile = db.query(CodeforcesProfile).filter(
            CodeforcesProfile.user_id == current_user.id
        ).first()
        
        if not profile:
            raise HTTPException(status_code=404, detail="Codeforces not connected")
        
        # Fetch submissions
        logger.info(f"Syncing Codeforces for handle: {profile.codeforces_handle}")
        submissions = CodeforcesService.get_user_submissions_sync(
            profile.codeforces_handle, limit=500
        )
        
        # Store submissions
        for submission in submissions:
            parsed = CodeforcesService.parse_submission(submission)
            
            # Check if exists
            existing = db.query(CodeforcesSubmission).filter(
                CodeforcesSubmission.user_id == current_user.id,
                CodeforcesSubmission.submission_id == parsed["submission_id"]
            ).first()
            
            if not existing:
                db_submission = CodeforcesSubmission(
                    user_id=current_user.id,
                    **parsed
                )
                db.add(db_submission)
        
        db.commit()
        
        # Update proficiency
        calculate_topic_proficiency(current_user.id, db)
        
        # Update profile stats
        successful_submissions = db.query(CodeforcesSubmission).filter(
            CodeforcesSubmission.user_id == current_user.id,
            CodeforcesSubmission.verdict == "OK"
        ).count()
        
        profile.problems_solved = successful_submissions
        profile.last_synced = datetime.utcnow()
        db.commit()
        
        return {
            "status": "success",
            "problems_synced": len(submissions),
            "problems_solved": successful_submissions,
            "message": f"Synced {len(submissions)} submissions"
        }
    
    except Exception as e:
        logger.error(f"Error syncing Codeforces: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to sync Codeforces data")


@router.post("/codeforces/disconnect")
def disconnect_codeforces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect Codeforces account"""
    profile = db.query(CodeforcesProfile).filter(
        CodeforcesProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Codeforces not connected")
    
    # Delete related data
    db.query(CodeforcesSubmission).filter(
        CodeforcesSubmission.user_id == current_user.id
    ).delete()
    
    db.delete(profile)
    db.commit()
    
    return {"message": "Codeforces account disconnected"}


# ===== GITHUB INTEGRATION =====

@router.get("/github/auth-url")
def get_github_auth_url():
    """Get GitHub OAuth authorization URL"""
    if not settings.GITHUB_CLIENT_ID:
        raise HTTPException(
            status_code=400,
            detail="GitHub OAuth not configured"
        )
    
    oauth_service = GitHubOAuthService(
        client_id=settings.GITHUB_CLIENT_ID,
        client_secret=settings.GITHUB_CLIENT_SECRET,
        redirect_uri=settings.GITHUB_REDIRECT_URI
    )
    
    auth_url = oauth_service.get_authorize_url(
        scopes=["read:user", "user:email", "public_repo"]
    )
    
    return {"auth_url": auth_url}


@router.get("/github/callback")
def github_oauth_callback(
    code: str,
    state: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Handle GitHub OAuth callback"""
    try:
        # Exchange code for token
        oauth_service = GitHubOAuthService(
            client_id=settings.GITHUB_CLIENT_ID,
            client_secret=settings.GITHUB_CLIENT_SECRET,
            redirect_uri=settings.GITHUB_REDIRECT_URI
        )
        
        token_response = oauth_service.exchange_code_for_token_sync(code)
        access_token = token_response.get("access_token")
        
        if not access_token:
            raise GitHubAPIError("No access token in response")
        
        # Fetch GitHub profile
        api_service = GitHubAPIService(access_token)
        github_profile = api_service.get_user_profile_sync(access_token)
        
        # Check if already connected
        existing = db.query(GitHubProfile).filter(
            GitHubProfile.user_id == current_user.id
        ).first()
        
        if existing:
            # Update existing
            existing.access_token = access_token
            existing.github_username = github_profile.get("login")
            existing.github_id = github_profile.get("id")
            existing.name = github_profile.get("name")
            existing.bio = github_profile.get("bio")
            existing.avatar_url = github_profile.get("avatar_url")
            existing.followers = github_profile.get("followers", 0)
            existing.following = github_profile.get("following", 0)
            existing.public_repos = github_profile.get("public_repos", 0)
            db.commit()
            gh_profile = existing
        else:
            # Create new
            gh_profile = GitHubProfile(
                user_id=current_user.id,
                access_token=access_token,
                github_username=github_profile.get("login"),
                github_id=github_profile.get("id"),
                name=github_profile.get("name"),
                bio=github_profile.get("bio"),
                avatar_url=github_profile.get("avatar_url"),
                profile_url=github_profile.get("html_url"),
                followers=github_profile.get("followers", 0),
                following=github_profile.get("following", 0),
                company=github_profile.get("company"),
                location=github_profile.get("location"),
                blog=github_profile.get("blog"),
                public_repos=github_profile.get("public_repos", 0),
                is_connected=True
            )
            db.add(gh_profile)
            db.commit()
            db.refresh(gh_profile)
        
        # Fetch repositories
        sync_github_repositories(current_user.id, access_token, db)
        
        return {
            "status": "success",
            "message": "GitHub connected successfully",
            "username": gh_profile.github_username,
            "redirect_url": f"{settings.FRONTEND_URL}/coding-workspace"
        }
    
    except Exception as e:
        logger.error(f"Error in GitHub callback: {str(e)}")
        raise HTTPException(status_code=500, detail="GitHub authentication failed")


@router.get("/github/profile", response_model=GitHubProfileResponse)
def get_github_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get connected GitHub profile"""
    profile = db.query(GitHubProfile).filter(
        GitHubProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="GitHub not connected")
    
    return GitHubProfileResponse.model_validate(profile)


@router.post("/github/disconnect")
def disconnect_github(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect GitHub account"""
    profile = db.query(GitHubProfile).filter(
        GitHubProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="GitHub not connected")
    
    # Delete related data
    db.query(GitHubRepository).filter(
        GitHubRepository.user_id == current_user.id
    ).delete()
    
    db.delete(profile)
    db.commit()
    
    return {"message": "GitHub account disconnected"}


# ===== TOPIC ANALYSIS =====

@router.get("/topics", response_model=List[TopicPerformanceResponse])
def get_all_topics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all topics with user's proficiency"""
    topics = db.query(
        ProblemTopic.id,
        ProblemTopic.topic_name,
        func.coalesce(TopicPerformance.problems_solved, 0).label('problems_solved'),
        func.coalesce(TopicPerformance.proficiency_score, 0).label('proficiency_score'),
        func.coalesce(TopicPerformance.proficiency_level, 'beginner').label('proficiency_level'),
        TopicPerformance.last_practice_date
    ).outerjoin(
        TopicPerformance,
        (ProblemTopic.id == TopicPerformance.topic_id) & 
        (TopicPerformance.user_id == current_user.id)
    ).all()
    
    result = []
    for row in topics:
        result.append({
            "id": row[0],
            "topic_name": row[1],
            "problems_solved": row[2],
            "proficiency_score": float(row[3]),
            "proficiency_level": row[4],
            "last_practice_date": row[5]
        })
    
    return result


@router.get("/topics/{topic_name}", response_model=TopicPerformanceResponse)
def get_topic_performance(
    topic_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get proficiency for a specific topic"""
    topic = db.query(ProblemTopic).filter(
        func.lower(ProblemTopic.topic_name) == topic_name.lower()
    ).first()
    
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    performance = db.query(TopicPerformance).filter(
        TopicPerformance.user_id == current_user.id,
        TopicPerformance.topic_id == topic.id
    ).first()
    
    if not performance:
        # Return default for new topic
        return {
            "id": str(topic.id),
            "topic_name": topic.topic_name,
            "problems_solved": 0,
            "proficiency_score": 0.0,
            "proficiency_level": "beginner",
            "last_practice_date": None
        }
    
    return TopicPerformanceResponse.model_validate(performance)


# ===== ROADMAP =====

@router.post("/roadmap/generate", response_model=CodingRoadmapResponse)
def generate_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered personalized roadmap"""
    try:
        # Get user's overall stats
        codeforces_submissions = db.query(CodeforcesSubmission).filter(
            CodeforcesSubmission.user_id == current_user.id
        ).all()
        
        total_solved = len([s for s in codeforces_submissions if s.verdict == "OK"])
        easy_solved = len([s for s in codeforces_submissions if s.verdict == "OK" and s.difficulty and s.difficulty <= 1500])
        medium_solved = len([s for s in codeforces_submissions if s.verdict == "OK" and s.difficulty and 1500 < s.difficulty <= 2500])
        hard_solved = len([s for s in codeforces_submissions if s.verdict == "OK" and s.difficulty and s.difficulty > 2500])
        
        stats = {
            "total_problems_solved": total_solved,
            "easy_solved": easy_solved,
            "medium_solved": medium_solved,
            "hard_solved": hard_solved
        }
        
        # Get topic performance
        topic_performance = {}
        all_topics = db.query(TopicPerformance).filter(
            TopicPerformance.user_id == current_user.id
        ).all()
        
        for perf in all_topics:
            topic_performance[perf.topic_id] = {
                "proficiency_score": perf.proficiency_score,
                "proficiency_level": perf.proficiency_level
            }
        
        # Generate roadmap
        roadmap_data = RoadmapGenerationService.generate_roadmap(stats, topic_performance)
        
        # Save roadmap
        roadmap = CodingRoadmap(
            user_id=current_user.id,
            title=roadmap_data["title"],
            description=roadmap_data["description"],
            difficulty_level=roadmap_data["difficulty_level"],
            total_phases=roadmap_data["total_phases"],
            duration_days=roadmap_data["duration_days"],
            start_date=roadmap_data["start_date"],
            target_completion_date=roadmap_data["target_completion_date"],
            weak_topics=roadmap_data["weak_topics"],
            strong_topics=roadmap_data["strong_topics"],
            target_topics=roadmap_data["target_topics"],
            ai_reasoning=roadmap_data["ai_reasoning"],
            generated_by="ai",
            is_active=True
        )
        
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        
        # Create phases
        for phase_data in roadmap_data["phases"]:
            phase = RoadmapPhase(
                roadmap_id=roadmap.id,
                phase_number=phase_data["phase_number"],
                title=phase_data["title"],
                description=phase_data.get("description"),
                duration_days=phase_data.get("duration_days"),
                weekly_hours=phase_data.get("weekly_hours"),
                topics=phase_data.get("topics", []),
                target_problems=phase_data.get("target_problems"),
                difficulty_range=phase_data.get("difficulty_range")
            )
            db.add(phase)
        
        db.commit()
        
        return CodingRoadmapResponse.model_validate(roadmap)
    
    except Exception as e:
        logger.error(f"Error generating roadmap: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate roadmap")


@router.get("/roadmap", response_model=CodingRoadmapResponse)
def get_current_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the user's current active roadmap"""
    roadmap = db.query(CodingRoadmap).filter(
        CodingRoadmap.user_id == current_user.id,
        CodingRoadmap.is_active == True
    ).order_by(CodingRoadmap.created_at.desc()).first()
    
    if not roadmap:
        raise HTTPException(status_code=404, detail="No active roadmap found")
    
    return CodingRoadmapResponse.model_validate(roadmap)


@router.get("/roadmap/progress")
def get_roadmap_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall roadmap progress"""
    roadmap = db.query(CodingRoadmap).filter(
        CodingRoadmap.user_id == current_user.id,
        CodingRoadmap.is_active == True
    ).first()
    
    if not roadmap:
        raise HTTPException(status_code=404, detail="No active roadmap")
    
    phases_progress = db.query(RoadmapProgress).filter(
        RoadmapProgress.user_id == current_user.id,
        RoadmapProgress.roadmap_id == roadmap.id
    ).all()
    
    total_phases = len(phases_progress)
    completed_phases = len([p for p in phases_progress if p.is_completed])
    
    total_problems_target = sum([p.problems_target or 0 for p in phases_progress])
    total_problems_completed = sum([p.problems_completed or 0 for p in phases_progress])
    
    overall_progress = (total_problems_completed / total_problems_target * 100) if total_problems_target > 0 else 0
    
    return {
        "roadmap_id": str(roadmap.id),
        "title": roadmap.title,
        "total_phases": total_phases,
        "completed_phases": completed_phases,
        "completion_percentage": round(overall_progress, 2),
        "problems_completed": total_problems_completed,
        "problems_target": total_problems_target,
        "start_date": roadmap.start_date,
        "target_completion": roadmap.target_completion_date
    }


@router.put("/roadmap/{phase_id}/progress")
def update_roadmap_phase_progress(
    phase_id: UUID,
    problems_completed: int,
    is_completed: Optional[bool] = False,
    notes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update progress on a roadmap phase"""
    phase = db.query(RoadmapPhase).filter(
        RoadmapPhase.id == phase_id
    ).first()
    
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")
    
    progress = db.query(RoadmapProgress).filter(
        RoadmapProgress.user_id == current_user.id,
        RoadmapProgress.phase_id == phase_id
    ).first()
    
    if not progress:
        # Create new progress record
        progress = RoadmapProgress(
            user_id=current_user.id,
            roadmap_id=phase.roadmap_id,
            phase_id=phase_id,
            problems_target=phase.target_problems
        )
        db.add(progress)
    
    progress.problems_completed = problems_completed
    progress.is_completed = is_completed
    if notes:
        progress.notes = notes
    
    if is_completed:
        progress.phase_completed = datetime.utcnow()
    
    if progress.problems_target:
        progress.completion_percentage = (problems_completed / progress.problems_target * 100)
    
    db.commit()
    db.refresh(progress)
    
    return {
        "status": "success",
        "phase_id": str(phase_id),
        "problems_completed": problems_completed,
        "is_completed": is_completed,
        "completion_percentage": progress.completion_percentage
    }


# ===== ANALYTICS =====

@router.get("/analytics/overview", response_model=CodingOverviewResponse)
def get_coding_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get coding workspace overview"""
    # Codeforces stats
    cf_profile = db.query(CodeforcesProfile).filter(
        CodeforcesProfile.user_id == current_user.id
    ).first()
    
    cf_submissions = db.query(CodeforcesSubmission).filter(
        CodeforcesSubmission.user_id == current_user.id,
        CodeforcesSubmission.verdict == "OK"
    ).all()
    
    # GitHub stats
    gh_profile = db.query(GitHubProfile).filter(
        GitHubProfile.user_id == current_user.id
    ).first()
    
    gh_repos = db.query(GitHubRepository).filter(
        GitHubRepository.user_id == current_user.id,
        GitHubRepository.is_fork == False
    ).all()
    
    # Difficulty breakdown
    easy_solved = len([s for s in cf_submissions if s.difficulty and s.difficulty <= 1500])
    medium_solved = len([s for s in cf_submissions if s.difficulty and 1500 < s.difficulty <= 2500])
    hard_solved = len([s for s in cf_submissions if s.difficulty and s.difficulty > 2500])
    
    # Recent activity
    recent_submissions = db.query(CodeforcesSubmission).filter(
        CodeforcesSubmission.user_id == current_user.id
    ).order_by(CodeforcesSubmission.created_time.desc()).limit(5).all()
    
    return {
        "total_problems_solved": len(cf_submissions),
        "easy_solved": easy_solved,
        "medium_solved": medium_solved,
        "hard_solved": hard_solved,
        "current_coding_streak": 0,  # Could implement streak logic
        "recent_activity": [
            {
                "problem_name": s.problem_name,
                "solved_at": s.created_time,
                "difficulty": s.difficulty
            }
            for s in recent_submissions
        ],
        "overall_performance": {
            "codeforces_rating": cf_profile.rating if cf_profile else 0,
            "codeforces_max_rating": cf_profile.max_rating if cf_profile else 0
        },
        "codeforces_rating": cf_profile.rating if cf_profile else None,
        "codeforces_problems_solved": len(cf_submissions),
        "github_repositories": len(gh_repos),
        "github_total_stars": sum([r.stars for r in gh_repos]) if gh_repos else None
    }


@router.get("/analytics/problems-by-topic")
def get_problems_by_topic(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get problem count breakdown by topic"""
    submissions = db.query(CodeforcesSubmission).filter(
        CodeforcesSubmission.user_id == current_user.id,
        CodeforcesSubmission.verdict == "OK"
    ).all()
    
    topic_breakdown = {}
    for submission in submissions:
        for tag in submission.tags or []:
            if tag not in topic_breakdown:
                topic_breakdown[tag] = {"count": 0, "problems": []}
            topic_breakdown[tag]["count"] += 1
            topic_breakdown[tag]["problems"].append(submission.problem_name)
    
    return {
        "topic_breakdown": topic_breakdown,
        "total_topics": len(topic_breakdown),
        "total_problems": len(submissions)
    }


@router.get("/analytics/activity-chart")
def get_activity_chart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, description="Number of days to analyze")
):
    """Get coding activity timeline data"""
    submissions = db.query(CodeforcesSubmission).filter(
        CodeforcesSubmission.user_id == current_user.id
    ).order_by(CodeforcesSubmission.created_time).all()
    
    # Group by date
    activity_by_date = {}
    for submission in submissions:
        if submission.created_time:
            date_key = submission.created_time.strftime("%Y-%m-%d")
            if date_key not in activity_by_date:
                activity_by_date[date_key] = {"solved": 0, "attempted": 0}
            
            if submission.verdict == "OK":
                activity_by_date[date_key]["solved"] += 1
            else:
                activity_by_date[date_key]["attempted"] += 1
    
    return {
        "activity_data": activity_by_date,
        "total_days_active": len(activity_by_date)
    }


# ===== HELPER FUNCTIONS =====

def sync_github_repositories(user_id: UUID, access_token: str, db: Session):
    """Sync GitHub repositories for a user"""
    try:
        api_service = GitHubAPIService(access_token)
        repos = api_service.get_user_repositories_sync(access_token)
        
        for repo in repos:
            existing = db.query(GitHubRepository).filter(
                GitHubRepository.user_id == user_id,
                GitHubRepository.repo_id == repo.get("id")
            ).first()
            
            if not existing:
                # Get languages
                languages_data = api_service.get_repository_languages_sync(repo.get("full_name")) if hasattr(api_service, 'get_repository_languages_sync') else {}
                languages = list(languages_data.keys()) if languages_data else []
                
                gh_repo = GitHubRepository(
                    user_id=user_id,
                    repo_id=repo.get("id"),
                    repo_name=repo.get("name"),
                    full_name=repo.get("full_name"),
                    description=repo.get("description"),
                    url=repo.get("html_url"),
                    language=repo.get("language"),
                    languages=languages,
                    stars=repo.get("stargazers_count", 0),
                    forks=repo.get("forks_count", 0),
                    watchers=repo.get("watchers_count", 0),
                    is_fork=repo.get("fork", False),
                    is_private=repo.get("private", False),
                    topics=repo.get("topics", [])
                )
                db.add(gh_repo)
        
        db.commit()
    except Exception as e:
        logger.error(f"Error syncing GitHub repositories: {str(e)}")


def sync_codeforces_submissions(user_id: UUID, db: Session):
    """Sync Codeforces submissions for a user"""
    try:
        profile = db.query(CodeforcesProfile).filter(
            CodeforcesProfile.user_id == user_id
        ).first()
        
        if not profile:
            return
        
        submissions = CodeforcesService.get_user_submissions_sync(profile.codeforces_handle, limit=500)
        
        for submission in submissions:
            parsed = CodeforcesService.parse_submission(submission)
            
            existing = db.query(CodeforcesSubmission).filter(
                CodeforcesSubmission.user_id == user_id,
                CodeforcesSubmission.submission_id == parsed["submission_id"]
            ).first()
            
            if not existing:
                db_submission = CodeforcesSubmission(
                    user_id=user_id,
                    **parsed
                )
                db.add(db_submission)
        
        db.commit()
        calculate_topic_proficiency(user_id, db)
    except Exception as e:
        logger.error(f"Error syncing Codeforces submissions: {str(e)}")


def calculate_topic_proficiency(user_id: UUID, db: Session):
    """Calculate proficiency scores for topics based on submissions"""
    try:
        submissions = db.query(CodeforcesSubmission).filter(
            CodeforcesSubmission.user_id == user_id
        ).all()
        
        proficiency = CodeforcesService.calculate_proficiency(
            [CodeforcesService.parse_submission(s) for s in submissions]
        )
        
        for topic_name, scores in proficiency.items():
            # Find or create topic
            topic = db.query(ProblemTopic).filter(
                func.lower(ProblemTopic.topic_name) == topic_name.lower()
            ).first()
            
            if topic:
                # Find or create performance record
                perf = db.query(TopicPerformance).filter(
                    TopicPerformance.user_id == user_id,
                    TopicPerformance.topic_id == topic.id
                ).first()
                
                if not perf:
                    perf = TopicPerformance(
                        user_id=user_id,
                        topic_id=topic.id
                    )
                    db.add(perf)
                
                perf.problems_solved = scores.get("solved", 0)
                perf.problems_attempted = scores.get("attempted", 0)
                perf.proficiency_score = scores.get("score", 0)
                perf.proficiency_level = scores.get("level", "beginner")
                perf.last_practice_date = datetime.utcnow()
        
        db.commit()
    except Exception as e:
        logger.error(f"Error calculating topic proficiency: {str(e)}")
