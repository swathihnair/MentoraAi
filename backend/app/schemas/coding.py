from pydantic import BaseModel
from datetime import datetime, date
from uuid import UUID
from typing import Optional, Dict, List
from enum import Enum


# ===== ENUMS =====

class DifficultyLevel(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class ProblemStatus(str, Enum):
    solved = "solved"
    attempted = "attempted"
    to_revisit = "to_revisit"


class ProficiencyLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"


class SkillCategory(str, Enum):
    programming = "programming"
    framework = "framework"
    tool = "tool"
    soft_skill = "soft_skill"


class RoadmapStatus(str, Enum):
    active = "active"
    completed = "completed"
    abandoned = "abandoned"


# ===== CODING ACTIVITY =====

class CodingActivityBase(BaseModel):
    platform: Optional[str] = None
    problem_name: str
    problem_link: Optional[str] = None
    problem_id: Optional[str] = None
    difficulty: DifficultyLevel
    topic: Optional[str] = None
    tags: Optional[List[str]] = None
    status: ProblemStatus
    time_taken_minutes: Optional[int] = None
    notes: Optional[str] = None
    solution_link: Optional[str] = None


class CodingActivityCreate(CodingActivityBase):
    pass


class CodingActivityResponse(CodingActivityBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ===== SKILLS =====

class SkillBase(BaseModel):
    name: str
    category: SkillCategory
    proficiency: ProficiencyLevel
    years_experience: Optional[int] = None
    verified: bool = False


class SkillCreate(SkillBase):
    pass


class SkillResponse(SkillBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ===== CODEFORCES SCHEMAS =====

class CodeforcesProfileResponse(BaseModel):
    id: UUID
    codeforces_handle: str
    codeforces_id: Optional[int]
    rating: int
    max_rating: int
    rank: Optional[str]
    max_rank: Optional[str]
    problems_solved: int
    problems_attempted: int
    contribution: int
    friend_of_count: int
    avatar_url: Optional[str]
    organization: Optional[str]
    city: Optional[str]
    country: Optional[str]
    last_synced: Optional[datetime]
    is_connected: bool
    
    model_config = {"from_attributes": True}


class CodeforcesSubmissionResponse(BaseModel):
    id: UUID
    submission_id: str
    problem_name: str
    problem_index: Optional[str]
    programming_language: Optional[str]
    verdict: str
    tags: List[str]
    difficulty: Optional[int]
    created_time: Optional[datetime]
    
    model_config = {"from_attributes": True}


# ===== GITHUB SCHEMAS =====

class GitHubProfileResponse(BaseModel):
    id: UUID
    github_username: str
    github_id: int
    name: Optional[str]
    bio: Optional[str]
    avatar_url: Optional[str]
    profile_url: Optional[str]
    public_repos: int
    followers: int
    following: int
    company: Optional[str]
    location: Optional[str]
    programming_languages: List[str]
    total_stars: int
    is_connected: bool
    
    model_config = {"from_attributes": True}


class GitHubRepositoryResponse(BaseModel):
    id: UUID
    repo_id: int
    repo_name: str
    full_name: str
    description: Optional[str]
    url: str
    language: Optional[str]
    languages: List[str]
    stars: int
    forks: int
    is_fork: bool
    is_private: bool
    topics: List[str]
    
    model_config = {"from_attributes": True}


# ===== TOPIC & PERFORMANCE =====

class ProblemTopicResponse(BaseModel):
    id: UUID
    topic_name: str
    category: Optional[str]
    description: Optional[str]
    difficulty_level: int
    
    model_config = {"from_attributes": True}


class TopicPerformanceResponse(BaseModel):
    id: UUID
    topic_name: str
    problems_solved: int
    problems_attempted: int
    proficiency_level: str
    proficiency_score: float
    last_practice_date: Optional[datetime]
    
    model_config = {"from_attributes": True}


# ===== ROADMAP SCHEMAS =====

class RoadmapPhaseResponse(BaseModel):
    id: UUID
    phase_number: int
    title: str
    description: Optional[str]
    duration_days: int
    weekly_hours: float
    topics: List[str]
    target_problems: int
    difficulty_range: str
    
    model_config = {"from_attributes": True}


class RoadmapPhaseResponse(BaseModel):
    id: UUID
    phase_number: int
    title: str
    description: Optional[str]
    duration_days: Optional[int]
    weekly_hours: Optional[float]
    topics: List[str]
    target_problems: Optional[int]
    difficulty_range: Optional[str]
    
    model_config = {"from_attributes": True}


class CodingRoadmapResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    difficulty_level: str
    total_phases: int
    duration_days: Optional[int]
    start_date: Optional[datetime]
    target_completion_date: Optional[datetime]
    status: str
    weak_topics: List[str]
    strong_topics: List[str]
    target_topics: List[str]
    ai_reasoning: Optional[str]
    created_at: datetime
    phases: List[RoadmapPhaseResponse] = []
    
    model_config = {"from_attributes": True}


class RoadmapProgressResponse(BaseModel):
    id: UUID
    phase_number: int
    phase_title: str
    problems_completed: int
    problems_target: int
    is_completed: bool
    completion_percentage: float
    phase_started: Optional[datetime]
    phase_completed: Optional[datetime]
    
    model_config = {"from_attributes": True}


# ===== COMBINED STATS & ANALYTICS =====

class CodingStatsResponse(BaseModel):
    total_problems: int
    problems_solved: int
    problems_attempted: int
    problems_to_revisit: int
    easy_problems: int
    medium_problems: int
    hard_problems: int
    topic_breakdown: Dict[str, int]
    success_rate: float


class CodingOverviewResponse(BaseModel):
    total_problems_solved: int
    easy_solved: int
    medium_solved: int
    hard_solved: int
    current_coding_streak: int
    recent_activity: List[Dict]
    overall_performance: Dict
    
    # Platform-specific
    codeforces_rating: Optional[int]
    codeforces_problems_solved: Optional[int]
    
    github_repositories: Optional[int]
    github_total_stars: Optional[int]
