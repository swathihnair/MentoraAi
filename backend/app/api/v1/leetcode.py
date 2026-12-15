"""
LeetCode Integration API Endpoints
Secure username-based connection system
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime
from typing import Optional
import logging
from uuid import UUID

from app.db.session import get_db
from app.services.leetcode_service import LeetCodeService, LeetCodeAPIError
from app.services.career_agent_coding import CareerAgentCoding
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.core.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/leetcode", tags=["leetcode"])


# ============================================================================
# TEST ENDPOINT (No auth required for quick testing)
# ============================================================================

@router.get("/test/{username}")
async def test_leetcode_profile(username: str):
    """
    Test endpoint - fetch LeetCode profile without auth
    For development/testing only
    """
    try:
        profile = await LeetCodeService.get_user_profile(username)
        return {
            "status": "success",
            "username": username,
            "profile_data": profile
        }
    except LeetCodeAPIError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch profile"
        )


@router.post("/connect-test")
async def connect_leetcode_test(username: str):
    """
    Test endpoint - connect without auth
    For development/testing only
    """
    try:
        profile = await LeetCodeService.get_user_profile(username)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found or is private. Please ensure your profile is public."
            )
        
        logger.info(f"Profile validated for {username}: {profile.get('total_solved')} problems solved")
        
        # For testing, just return the profile without saving to DB
        return {
            "status": "connected",
            "username": username,
            "platform": "leetcode",
            "profile_data": profile,
            "message": f"Successfully fetched {username}!"
        }
    
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error for {username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error connecting LeetCode account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to connect LeetCode account"
        )


@router.get("/career-recommendation-test")
async def get_career_recommendation_test(username: str = "tourist"):
    """
    Test endpoint - get career recommendation without auth
    For development/testing only
    """
    try:
        # Fetch profile
        profile = await LeetCodeService.get_user_profile(username)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found"
            )
        
        # Generate career recommendation
        career_agent = CareerAgentCoding()
        recommendation = career_agent.generate_full_career_recommendation(profile)
        
        return {
            "status": "success",
            "username": username,
            "data": recommendation
        }
    
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating recommendation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendation: {str(e)}"
        )


@router.get("/analysis-test")
async def get_analysis_test(username: str = "tourist"):
    """
    Test endpoint - get basic analysis without auth
    For development/testing only
    """
    try:
        # Fetch profile
        profile = await LeetCodeService.get_user_profile(username)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found"
            )
        
        # Return basic analysis
        return {
            "status": "success",
            "username": username,
            "analysis": {
                "total_solved": profile.get("total_solved"),
                "easy_solved": profile.get("easy_solved"),
                "medium_solved": profile.get("medium_solved"),
                "hard_solved": profile.get("hard_solved"),
                "acceptance_rate": profile.get("acceptance_rate"),
                "problem_distribution": {
                    "easy_percentage": round((profile.get("easy_solved", 0) / profile.get("total_solved", 1)) * 100, 1) if profile.get("total_solved", 0) > 0 else 0,
                    "medium_percentage": round((profile.get("medium_solved", 0) / profile.get("total_solved", 1)) * 100, 1) if profile.get("total_solved", 0) > 0 else 0,
                    "hard_percentage": round((profile.get("hard_solved", 0) / profile.get("total_solved", 1)) * 100, 1) if profile.get("total_solved", 0) > 0 else 0,
                }
            }
        }
    
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error getting analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get analysis: {str(e)}"
        )


@router.delete("/disconnect-test")
async def disconnect_leetcode_test():
    """
    Test endpoint - disconnect without auth
    For development/testing only
    """
    return {
        "status": "disconnected",
        "message": "Successfully disconnected from LeetCode"
    }


# ============================================================================
# Models (would typically be in models folder)
# ============================================================================

class CodingAccount:
    """SQLAlchemy model for coding_accounts table"""
    # This would be defined in models - shown for reference
    pass


# ============================================================================
# Endpoints
# ============================================================================

@router.post("/connect")
async def connect_leetcode(
    username: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Connect a LeetCode account to the student's profile
    
    Flow:
    1. Validate that the username is accessible on LeetCode
    2. Fetch public profile data
    3. Store connection in database
    4. Return success with profile summary
    
    Args:
        username: LeetCode username (public profile)
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Connected account info with profile data
        
    Raises:
        HTTPException: If username invalid or profile not accessible
    """
    if not username or not isinstance(username, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid username format"
        )
    
    username = username.strip()
    
    # Validate username against LeetCode
    logger.info(f"Validating LeetCode username: {username}")
    
    try:
        # Fetch and validate profile
        profile = await LeetCodeService.get_user_profile(username)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found or is private. Please ensure your profile is public."
            )
        
        logger.info(f"Profile validated for {username}: {profile.get('total_solved')} problems solved")
        
        # Check if connection already exists
        existing = db.execute(
            f"""
            SELECT id FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode' 
            AND username = '{username}'
            """
        ).first()
        
        if existing:
            # Update existing connection
            db.execute(
                f"""
                UPDATE coding_accounts 
                SET connection_status = 'connected',
                    total_solved = {profile['total_solved']},
                    easy_solved = {profile['easy_solved']},
                    medium_solved = {profile['medium_solved']},
                    hard_solved = {profile['hard_solved']},
                    acceptance_rate = {profile['acceptance_rate']},
                    last_synced_at = '{datetime.utcnow().isoformat()}',
                    updated_at = '{datetime.utcnow().isoformat()}'
                WHERE student_id = '{current_user.id}' 
                AND platform = 'leetcode'
                """
            )
            db.commit()
            connection_id = existing[0]
        else:
            # Create new connection
            db.execute(
                f"""
                INSERT INTO coding_accounts 
                (student_id, platform, username, connection_status, 
                 total_solved, easy_solved, medium_solved, hard_solved, 
                 acceptance_rate, last_synced_at)
                VALUES 
                ('{current_user.id}', 'leetcode', '{username}', 'connected',
                 {profile['total_solved']}, {profile['easy_solved']}, 
                 {profile['medium_solved']}, {profile['hard_solved']},
                 {profile['acceptance_rate']}, '{datetime.utcnow().isoformat()}')
                """
            )
            db.commit()
            connection_id = str(UUID(int=db.execute("SELECT last_insert_rowid()").scalar()))
        
        return {
            "status": "connected",
            "username": username,
            "platform": "leetcode",
            "profile_data": profile,
            "connection_id": connection_id,
            "message": f"Successfully connected {username}!"
        }
    
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error for {username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error connecting LeetCode account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to connect LeetCode account"
        )


@router.get("/profile")
async def get_leetcode_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Fetch connected LeetCode profile information
    
    Returns cached data from database
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        LeetCode profile data
        
    Raises:
        HTTPException: If no connected account
    """
    try:
        result = db.execute(
            f"""
            SELECT username, total_solved, easy_solved, medium_solved, 
                   hard_solved, acceptance_rate, last_synced_at
            FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode' 
            AND connection_status = 'connected'
            LIMIT 1
            """
        ).first()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No LeetCode account connected"
            )
        
        return {
            "username": result[0],
            "total_solved": result[1],
            "easy_solved": result[2],
            "medium_solved": result[3],
            "hard_solved": result[4],
            "acceptance_rate": float(result[5]) if result[5] else 0,
            "last_synced_at": result[6].isoformat() if result[6] else None
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch profile"
        )


@router.post("/sync")
async def sync_leetcode_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Sync latest LeetCode profile data
    
    Fetches latest public profile and updates database
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Updated profile data
        
    Raises:
        HTTPException: If sync fails
    """
    try:
        # Get stored username
        result = db.execute(
            f"""
            SELECT username FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode' 
            AND connection_status = 'connected'
            LIMIT 1
            """
        ).first()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No LeetCode account connected"
            )
        
        username = result[0]
        
        # Fetch fresh data from LeetCode
        logger.info(f"Syncing LeetCode profile for {username}")
        profile = await LeetCodeService.get_user_profile(username)
        
        # Update database
        db.execute(
            f"""
            UPDATE coding_accounts 
            SET total_solved = {profile['total_solved']},
                easy_solved = {profile['easy_solved']},
                medium_solved = {profile['medium_solved']},
                hard_solved = {profile['hard_solved']},
                acceptance_rate = {profile['acceptance_rate']},
                last_synced_at = '{datetime.utcnow().isoformat()}',
                updated_at = '{datetime.utcnow().isoformat()}'
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode'
            """
        )
        db.commit()
        
        logger.info(f"Synced successfully: {profile['total_solved']} problems")
        
        return {
            "status": "synced",
            "username": username,
            "profile_data": profile,
            "message": "Profile synced successfully"
        }
    
    except LeetCodeAPIError as e:
        logger.warning(f"Sync failed for {username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to sync profile. Please check if your profile is public."
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error syncing profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to sync profile"
        )


@router.delete("/disconnect")
async def disconnect_leetcode(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Disconnect LeetCode account
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Confirmation message
    """
    try:
        result = db.execute(
            f"""
            DELETE FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode'
            """
        )
        db.commit()
        
        if result.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No LeetCode account found to disconnect"
            )
        
        logger.info(f"Disconnected LeetCode account for user {current_user.id}")
        
        return {
            "status": "disconnected",
            "message": "LeetCode account disconnected successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error disconnecting account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to disconnect account"
        )


@router.get("/analysis")
async def get_coding_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-generated analysis of coding performance
    
    Uses Career Agent to analyze strengths, weaknesses, and recommendations
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Analysis with recommendations
    """
    try:
        result = db.execute(
            f"""
            SELECT username, total_solved, easy_solved, medium_solved, 
                   hard_solved, acceptance_rate
            FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode' 
            AND connection_status = 'connected'
            LIMIT 1
            """
        ).first()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No LeetCode account connected"
            )
        
        profile_data = {
            "username": result[0],
            "total_solved": result[1],
            "easy_solved": result[2],
            "medium_solved": result[3],
            "hard_solved": result[4],
            "acceptance_rate": result[5]
        }
        
        analysis = LeetCodeService.get_topics_analysis(profile_data)
        
        return {
            "profile_summary": profile_data,
            "analysis": analysis
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate analysis"
        )


@router.get("/career-recommendation")
async def get_career_recommendation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    username: Optional[str] = None
):
    """
    Get comprehensive career recommendation using Career Agent
    
    Analyzes the user's connected LeetCode profile and generates:
    - Skill level assessment
    - Suitable career paths
    - Personalized learning roadmap
    - Weak areas identification
    - FAANG interview prep plan
    - Next actions
    
    Args:
        current_user: Authenticated user
        db: Database session
        username: Optional LeetCode username (uses profile's connected account if not provided)
        
    Returns:
        Complete career recommendation
    """
    try:
        from app.services.career_agent_coding import CareerAgentCoding
        
        # Get LeetCode username from user's profile if not provided
        if not username:
            profile = db.query(StudentProfile).filter(
                StudentProfile.user_id == current_user.id
            ).first()
            
            if not profile or not profile.leetcode_username:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No connected LeetCode account. Please connect your account first."
                )
            
            username = profile.leetcode_username
        
        logger.info(f"Generating career recommendation for user {current_user.id} using LeetCode account: {username}")
        
        # Fetch real LeetCode profile data
        profile_data = await LeetCodeService.get_user_profile(username)
        
        if not profile_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found or is private"
            )
        
        # Generate career recommendation using actual data
        recommendation = CareerAgentCoding.generate_full_career_recommendation(profile_data)
        
        return {
            "status": "success",
            "username": username,
            "user_id": str(current_user.id),
            "data": recommendation
        }
    
    except HTTPException:
        raise
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error for {username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating career recommendation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate career recommendation"
        )


@router.get("/interview-prep")
async def get_interview_prep_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get FAANG interview preparation plan
    
    Returns personalized interview prep roadmap
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Interview preparation plan
    """
    try:
        from app.services.career_agent_coding import CareerAgentCoding
        
        result = db.execute(
            f"""
            SELECT total_solved, easy_solved, medium_solved, hard_solved
            FROM coding_accounts 
            WHERE student_id = '{current_user.id}' 
            AND platform = 'leetcode' 
            AND connection_status = 'connected'
            LIMIT 1
            """
        ).first()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No LeetCode account connected"
            )
        
        profile_data = {
            "total_solved": result[0],
            "easy_solved": result[1],
            "medium_solved": result[2],
            "hard_solved": result[3]
        }
        
        prep_plan = CareerAgentCoding.generate_interview_prep_plan(profile_data)
        
        return {
            "status": "success",
            "data": prep_plan
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating interview prep plan: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate interview prep plan"
        )


@router.get("/profile-analysis")
async def get_profile_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get AI-powered analysis of LeetCode profile using Groq
    Returns analysis based on connected LeetCode account
    """
    try:
        logger.info(f"Getting profile analysis for user: {current_user}")
        
        if not current_user:
            logger.error("User validation failed: current_user is None")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not authenticated"
            )
        
        # Get LeetCode profile from student profile
        profile = db.query(StudentProfile).filter(
            StudentProfile.user_id == current_user.id
        ).first()
        
        if not profile or not profile.leetcode_username:
            logger.info(f"No connected LeetCode for user {current_user.id}")
            # Return demo analysis if no LeetCode connected
            demo_profile = {
                "username": "demo_user",
                "total_solved": 150,
                "easy_solved": 60,
                "medium_solved": 70,
                "hard_solved": 20,
                "acceptance_rate": 42.5,
            }
            return {
                "status": "success",
                "username": "demo_user",
                "analysis": {
                    "skill_level": "Advanced",
                    "skill_score": 75,
                    "strengths": ["Problem Solving", "Algorithm Design"],
                    "weak_areas": [{"topic": "Dynamic Programming", "severity": "Medium"}],
                    "next_career_level": "Senior Software Engineer",
                    "estimated_days_to_goal": 60,
                    "total_problems_to_solve": 200,
                    "daily_problem_target": 3
                },
                "is_demo": True
            }
        
        # Fetch real LeetCode profile data
        logger.info(f"Fetching LeetCode profile for {profile.leetcode_username}")
        profile_data = await LeetCodeService.get_user_profile(profile.leetcode_username)
        
        if not profile_data:
            logger.error(f"LeetCode profile not found: {profile.leetcode_username}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found or is private"
            )
        
        logger.info(f"Got LeetCode data: {profile.leetcode_username}")
        
        # Return analysis directly (use Groq if key available, otherwise use fallback)
        try:
            from app.services.groq_analysis_service import GroqAnalysisService
            analysis = await GroqAnalysisService.analyze_profile(profile_data)
        except Exception as groq_err:
            logger.warning(f"Groq error: {groq_err}, using fallback")
            # Fallback analysis
            total = profile_data.get("total_solved", 0)
            analysis = {
                "skill_level": "Advanced" if total > 100 else "Intermediate" if total > 50 else "Beginner",
                "skill_score": min(100, int(total / 1.5)),
                "strengths": ["Problem Solving", "Algorithm Design"],
                "weak_areas": [{"topic": "Dynamic Programming", "severity": "Medium", "reason": "Less practice"}],
                "next_career_level": "Senior Software Engineer",
                "estimated_days_to_goal": 60,
                "total_problems_to_solve": 200,
                "daily_problem_target": 3
            }
        
        return {
            "status": "success",
            "username": profile.leetcode_username,
            "profile_data": profile_data,
            "analysis": analysis
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profile analysis error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze profile: {str(e)}"
        )


@router.get("/profile-analysis-demo")
async def get_profile_analysis_demo():
    """
    Public demo endpoint - returns analysis for demo LeetCode profile
    NO AUTHENTICATION REQUIRED - For testing/demo purposes
    """
    try:
        from app.services.groq_analysis_service import GroqAnalysisService
        
        logger.info("Getting DEMO profile analysis (public endpoint)")
        
        # Use demo profile data
        demo_profile = {
            "username": "demo_user",
            "total_solved": 150,
            "easy_solved": 60,
            "medium_solved": 70,
            "hard_solved": 20,
            "acceptance_rate": 42.5,
            "easy_beats": 65.3,
            "medium_beats": 45.2,
            "hard_beats": 28.1
        }
        
        logger.info("Analyzing DEMO profile")
        
        # Get analysis from Groq
        analysis = await GroqAnalysisService.analyze_profile(demo_profile)
        
        return {
            "status": "success",
            "username": "demo_user",
            "profile_data": demo_profile,
            "analysis": analysis,
            "is_demo": True
        }
    
    except Exception as e:
        logger.error(f"Error in demo analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate demo analysis: {str(e)}"
        )


@router.get("/study-plan")
async def get_study_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = 60
):
    """
    Get personalized day-by-day study plan using Groq
    
    Returns:
    - 4-phase learning plan
    - Daily breakdown with:
      - Topics to study
      - Problems to solve
      - Focus areas
      - Expected time commitment
    - Weekly milestones
    - Problems to avoid (already completed)
    
    Args:
        current_user: Authenticated user
        db: Database session
        days: Number of days for the plan (default: 60)
        
    Returns:
        Detailed day-by-day study plan from Groq AI
    """
    try:
        from app.services.groq_analysis_service import GroqAnalysisService
        
        # Get student profile
        profile = db.query(StudentProfile).filter(
            StudentProfile.user_id == current_user.id
        ).first()
        
        if not profile or not profile.leetcode_username:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No connected LeetCode account"
            )
        
        # Fetch LeetCode profile
        profile_data = await LeetCodeService.get_user_profile(profile.leetcode_username)
        
        if not profile_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found"
            )
        
        # Get dream role if available
        dream_role = profile.dream_role or "Software Engineer"
        
        logger.info(f"Generating {days}-day study plan for user {current_user.id} targeting {dream_role}")
        
        # Generate study plan from Groq
        study_plan = await GroqAnalysisService.generate_study_plan(
            profile_data,
            dream_role,
            days_available=days
        )
        
        return {
            "status": "success",
            "username": profile.leetcode_username,
            "dream_role": dream_role,
            "days": days,
            "study_plan": study_plan
        }
    
    except HTTPException:
        raise
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating study plan: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate study plan: {str(e)}"
        )


@router.get("/strengths-weaknesses")
async def get_strengths_weaknesses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed strengths and weaknesses analysis using Groq
    
    Returns:
    - Key strengths
    - Key weaknesses
    - Coding patterns identified
    - Improvement areas with priority
    - Quick wins to focus on
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Detailed strengths/weaknesses analysis
    """
    try:
        from app.services.groq_analysis_service import GroqAnalysisService
        
        profile = db.query(StudentProfile).filter(
            StudentProfile.user_id == current_user.id
        ).first()
        
        if not profile or not profile.leetcode_username:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No connected LeetCode account"
            )
        
        profile_data = await LeetCodeService.get_user_profile(profile.leetcode_username)
        
        if not profile_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="LeetCode profile not found"
            )
        
        logger.info(f"Analyzing strengths/weaknesses for user {current_user.id}")
        
        analysis = await GroqAnalysisService.analyze_strengths_weaknesses(profile_data)
        
        return {
            "status": "success",
            "username": profile.leetcode_username,
            "analysis": analysis
        }
    
    except HTTPException:
        raise
    except LeetCodeAPIError as e:
        logger.warning(f"LeetCode API error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error analyzing: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze: {str(e)}"
        )



