from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
import logging

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user
)
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.coding import CodingRoadmap, RoadmapPhase
from app.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/signup", response_model=TokenResponse)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if student_id is already taken
    if user_data.student_id:
        existing_student = db.query(User).filter(User.student_id == user_data.student_id).first()
        if existing_student:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student ID already registered"
            )
    
    # Create user
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        student_id=user_data.student_id,
        hashed_password=get_password_hash(user_data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Store student signup in Supabase if student_id is provided
    # Note: Supabase integration will be enabled after resolving dependency issues
    if user_data.student_id:
        logger.info(f"Student signup created with ID: {user_data.student_id}")
        # TODO: Uncomment when Supabase dependencies are resolved
        # try:
        #     from app.services.student_service import StudentService
        #     supabase_result = StudentService.create_student_signup(
        #         student_id=user_data.student_id,
        #         email=user_data.email,
        #         full_name=user_data.full_name,
        #         dream_role=user_data.dream_role or "software-engineer",
        #         additional_data={
        #             "user_id": str(user.id),
        #             "signup_date": datetime.utcnow().isoformat()
        #         }
        #     )
        # except Exception as e:
        #     logger.error(f"Error storing student in Supabase: {str(e)}")
    
    # Create student profile with dream role and leetcode username
    profile = StudentProfile(
        user_id=user.id,
        dream_role=user_data.dream_role or "software-engineer",
        leetcode_username=user_data.leetcode_username
    )
    db.add(profile)
    db.commit()
    
    # Auto-connect LeetCode profile if username provided
    if user_data.leetcode_username:
        try:
            from app.services.leetcode_service import LeetCodeService
            result = LeetCodeService.connect_profile(
                db,
                user.id,
                user_data.leetcode_username
            )
            if result['success']:
                logger.info(f"LeetCode profile auto-connected for user {user.id}")
            else:
                logger.warning(f"Failed to auto-connect LeetCode: {result.get('error')}")
        except Exception as e:
            logger.error(f"Error auto-connecting LeetCode profile: {str(e)}")
    
    # Try to generate initial roadmap based on dream role
    try:
        _generate_initial_roadmap_for_user(user.id, user_data.dream_role or "software-engineer", db)
    except Exception as e:
        logger.warning(f"Failed to generate initial roadmap: {e}")
    
    # Generate token
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


def _generate_initial_roadmap_for_user(user_id, dream_role: str, db: Session):
    """Helper function to generate initial roadmap based on dream role"""
    
    roadmap_templates = {
        "software-engineer": {
            "title": "Software Engineer Roadmap",
            "description": "Build foundational skills to become a versatile software engineer",
            "difficulty": "beginner",
            "phases": [
                {
                    "number": 1,
                    "title": "Foundation: Core Data Structures",
                    "description": "Master arrays, strings, and hash maps - the building blocks",
                    "topics": ["Arrays", "Strings", "Hash Maps"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Easy"
                },
                {
                    "number": 2,
                    "title": "Essential Algorithms",
                    "description": "Learn sorting, searching, and basic recursion",
                    "topics": ["Sorting", "Searching", "Recursion"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Easy-Medium"
                },
                {
                    "number": 3,
                    "title": "Intermediate Structures",
                    "description": "Linked lists, stacks, queues, and trees",
                    "topics": ["Linked Lists", "Stacks", "Queues", "Binary Trees"],
                    "problems": 35,
                    "weeks": 3,
                    "difficulty": "Medium"
                },
                {
                    "number": 4,
                    "title": "Advanced Problem Solving",
                    "description": "Dynamic Programming, Graphs, and Optimization",
                    "topics": ["Dynamic Programming", "Graphs", "Greedy"],
                    "problems": 35,
                    "weeks": 3,
                    "difficulty": "Medium-Hard"
                }
            ]
        },
        "faang-engineer": {
            "title": "FAANG Interview Preparation",
            "description": "Targeted preparation for FAANG company interviews",
            "difficulty": "intermediate",
            "phases": [
                {
                    "number": 1,
                    "title": "Interview Essentials",
                    "description": "Arrays, strings, and hash maps - most common in interviews",
                    "topics": ["Arrays", "Strings", "Hash Maps"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 2,
                    "title": "Tree & Graph Mastery",
                    "description": "Binary trees, BST, and graph problems",
                    "topics": ["Binary Trees", "Binary Search Trees", "Graphs"],
                    "problems": 35,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 3,
                    "title": "Advanced Algorithms",
                    "description": "DP patterns and optimization techniques",
                    "topics": ["Dynamic Programming", "Backtracking"],
                    "problems": 35,
                    "weeks": 2,
                    "difficulty": "Hard"
                },
                {
                    "number": 4,
                    "title": "Interview Simulation",
                    "description": "Mock interviews and system design basics",
                    "topics": ["All topics", "System Design", "Problem Solving"],
                    "problems": 40,
                    "weeks": 2,
                    "difficulty": "Hard"
                }
            ]
        },
        "backend-developer": {
            "title": "Backend Developer Roadmap",
            "description": "Focus on backend algorithms and scalable system design",
            "difficulty": "intermediate",
            "phases": [
                {
                    "number": 1,
                    "title": "Data Structures Fundamentals",
                    "description": "Arrays, hashing, and basic structures",
                    "topics": ["Arrays", "Hash Maps", "Design Patterns"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Easy-Medium"
                },
                {
                    "number": 2,
                    "title": "Database & Caching",
                    "description": "Database design and caching strategies",
                    "topics": ["Database Concepts", "Caching Patterns"],
                    "problems": 20,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 3,
                    "title": "Distributed Systems",
                    "description": "Consistency, availability, scalability",
                    "topics": ["Graph Algorithms", "Load Balancing"],
                    "problems": 25,
                    "weeks": 3,
                    "difficulty": "Hard"
                },
                {
                    "number": 4,
                    "title": "Advanced Backend Topics",
                    "description": "Optimization and system design patterns",
                    "topics": ["Dynamic Programming", "Optimization Techniques"],
                    "problems": 30,
                    "weeks": 3,
                    "difficulty": "Hard"
                }
            ]
        },
        "full-stack": {
            "title": "Full Stack Developer Roadmap",
            "description": "Balanced learning for both frontend and backend",
            "difficulty": "beginner",
            "phases": [
                {
                    "number": 1,
                    "title": "Foundation",
                    "description": "Core data structures and algorithms",
                    "topics": ["Arrays", "Strings", "Hash Maps", "Sorting"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Easy-Medium"
                },
                {
                    "number": 2,
                    "title": "Intermediate Concepts",
                    "description": "Trees, graphs, and tree algorithms",
                    "topics": ["Binary Trees", "Graphs", "BFS/DFS"],
                    "problems": 35,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 3,
                    "title": "API & Database Design",
                    "description": "API design patterns and database optimization",
                    "topics": ["REST Patterns", "Database Queries"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 4,
                    "title": "Performance Optimization",
                    "description": "Frontend and backend optimization",
                    "topics": ["Caching", "Query Optimization", "DP"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Hard"
                }
            ]
        },
        "data-engineer": {
            "title": "Data Engineer Roadmap",
            "description": "Focus on data processing and large-scale systems",
            "difficulty": "intermediate",
            "phases": [
                {
                    "number": 1,
                    "title": "Data Structures",
                    "description": "Arrays, strings, and hash maps for data processing",
                    "topics": ["Arrays", "Strings", "Hash Maps"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Easy-Medium"
                },
                {
                    "number": 2,
                    "title": "Graph & Tree Algorithms",
                    "description": "Graph processing for data pipelines",
                    "topics": ["Graphs", "Tree Algorithms", "BFS/DFS"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 3,
                    "title": "Stream Processing",
                    "description": "Real-time data processing patterns",
                    "topics": ["Sliding Window", "Streams"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 4,
                    "title": "Scalable Solutions",
                    "description": "Optimization and distributed computing",
                    "topics": ["Dynamic Programming", "Optimization"],
                    "problems": 30,
                    "weeks": 2,
                    "difficulty": "Hard"
                }
            ]
        },
        "ai-ml-engineer": {
            "title": "AI/ML Engineer Roadmap",
            "description": "Mathematical foundations and algorithms",
            "difficulty": "advanced",
            "phases": [
                {
                    "number": 1,
                    "title": "Mathematical Foundations",
                    "description": "Linear algebra and matrix operations",
                    "topics": ["Arrays", "Matrix Operations"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Medium"
                },
                {
                    "number": 2,
                    "title": "Graph Neural Networks",
                    "description": "Graph algorithms for neural networks",
                    "topics": ["Graphs", "BFS/DFS", "Backtracking"],
                    "problems": 30,
                    "weeks": 3,
                    "difficulty": "Hard"
                },
                {
                    "number": 3,
                    "title": "Optimization Techniques",
                    "description": "DP and gradient-based optimization",
                    "topics": ["Dynamic Programming", "Optimization"],
                    "problems": 30,
                    "weeks": 3,
                    "difficulty": "Hard"
                },
                {
                    "number": 4,
                    "title": "Advanced Algorithms",
                    "description": "Advanced topics for ML systems",
                    "topics": ["Greedy Algorithms", "Advanced DP"],
                    "problems": 35,
                    "weeks": 3,
                    "difficulty": "Hard"
                }
            ]
        },
        "devops-engineer": {
            "title": "DevOps Engineer Roadmap",
            "description": "Infrastructure and system optimization",
            "difficulty": "intermediate",
            "phases": [
                {
                    "number": 1,
                    "title": "System Basics",
                    "description": "Core algorithms for system design",
                    "topics": ["Arrays", "Sorting", "Hashing"],
                    "problems": 20,
                    "weeks": 1,
                    "difficulty": "Easy"
                },
                {
                    "number": 2,
                    "title": "Distributed Systems",
                    "description": "Understanding distributed algorithms",
                    "topics": ["Graphs", "Consistency Algorithms"],
                    "problems": 30,
                    "weeks": 3,
                    "difficulty": "Hard"
                },
                {
                    "number": 3,
                    "title": "Scaling & Load Balancing",
                    "description": "Optimization for large-scale systems",
                    "topics": ["Graph Algorithms", "Load Balancing"],
                    "problems": 25,
                    "weeks": 2,
                    "difficulty": "Hard"
                },
                {
                    "number": 4,
                    "title": "Monitoring & Logging",
                    "description": "System monitoring and optimization",
                    "topics": ["Data Structures", "Optimization"],
                    "problems": 20,
                    "weeks": 2,
                    "difficulty": "Medium"
                }
            ]
        }
    }
    
    # Get template for dream role (default to software-engineer if not found)
    template = roadmap_templates.get(dream_role, roadmap_templates["software-engineer"])
    
    # Create new roadmap
    total_weeks = sum(phase["weeks"] for phase in template["phases"])
    roadmap = CodingRoadmap(
        user_id=user_id,
        title=template["title"],
        description=template["description"],
        difficulty_level=template["difficulty"],
        total_phases=len(template["phases"]),
        duration_days=total_weeks * 7,
        start_date=datetime.utcnow(),
        target_completion_date=datetime.utcnow() + timedelta(weeks=total_weeks),
        generated_by="ai_signup",
        ai_reasoning=f"Automatically generated based on selected dream role: {dream_role}"
    )
    db.add(roadmap)
    db.flush()  # Get the roadmap ID without committing
    
    # Create phases
    for phase_data in template["phases"]:
        phase = RoadmapPhase(
            roadmap_id=roadmap.id,
            phase_number=phase_data["number"],
            title=phase_data["title"],
            description=phase_data["description"],
            topics=phase_data["topics"],
            target_problems=phase_data["problems"],
            difficulty_range=phase_data["difficulty"],
            duration_days=phase_data["weeks"] * 7,
            weekly_hours=12  # Default
        )
        db.add(phase)
    
    db.commit()


@router.post("/signin", response_model=TokenResponse)
def signin(credentials: UserLogin, db: Session = Depends(get_db)):
    # Find user
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Generate token
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    return UserResponse.model_validate(current_user)
