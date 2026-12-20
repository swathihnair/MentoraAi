import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON, Float, Boolean, Date
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class CodingActivity(Base):
    __tablename__ = "coding_activities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    platform = Column(String(255))  # leetcode, codeforces, hackerrank, etc.
    problem_name = Column(String(255), nullable=False)
    problem_link = Column(String(255))
    problem_id = Column(String(255))  # External ID from platform
    
    difficulty = Column(String(255))  # easy, medium, hard
    topic = Column(String(255))
    tags = Column(JSON, default=list)  # Multiple tags/topics
    
    status = Column(String(255))  # solved, attempted, to_revisit
    time_taken_minutes = Column(Integer)
    
    notes = Column(Text)
    solution_link = Column(String(255))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    name = Column(String(255), nullable=False)
    category = Column(String(255))  # programming, framework, tool, soft_skill
    proficiency = Column(String(255))  # beginner, intermediate, advanced, expert
    
    years_experience = Column(Integer)
    
    verified = Column(String(255), default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ===== CODEFORCES MODELS =====

class CodeforcesProfile(Base):
    __tablename__ = "codeforces_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    
    codeforces_handle = Column(String(255), nullable=False, unique=True, index=True)
    codeforces_id = Column(Integer)
    
    rating = Column(Integer, default=0)
    max_rating = Column(Integer, default=0)
    rank = Column(String(255))
    max_rank = Column(String(255))
    
    problems_solved = Column(Integer, default=0)
    problems_attempted = Column(Integer, default=0)
    
    contribution = Column(Integer, default=0)
    friend_of_count = Column(Integer, default=0)
    
    avatar_url = Column(String(255))
    organization = Column(String(255))
    city = Column(String(255))
    country = Column(String(255))
    
    last_synced = Column(DateTime)
    is_connected = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CodeforcesSubmission(Base):
    __tablename__ = "codeforces_submissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    submission_id = Column(String(255), nullable=False, index=True)
    problem_id = Column(String(255), nullable=False)
    problem_name = Column(String(255), nullable=False)
    problem_index = Column(String(255))
    
    programming_language = Column(String(255))
    verdict = Column(String(255))  # OK, COMPILATION_ERROR, RUNTIME_ERROR, TIME_LIMIT_EXCEEDED, etc.


# ===== LEETCODE MODELS =====

class LeetCodeProfile(Base):
    __tablename__ = "leetcode_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    
    leetcode_username = Column(String(255), nullable=False, unique=True, index=True)
    profile_url = Column(String(255))
    
    real_name = Column(String(255))
    avatar_url = Column(String(255))
    ranking = Column(Integer)
    reputation = Column(Integer)
    
    is_connected = Column(Boolean, default=True)
    sync_status = Column(String(255), default="pending")  # pending, syncing, success, failed
    last_synced_at = Column(DateTime)
    
    connected_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LeetCodeStatistics(Base):
    __tablename__ = "leetcode_statistics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    total_solved = Column(Integer, default=0)
    easy_solved = Column(Integer, default=0)
    medium_solved = Column(Integer, default=0)
    hard_solved = Column(Integer, default=0)
    
    total_questions = Column(Integer)
    easy_total = Column(Integer)
    medium_total = Column(Integer)
    hard_total = Column(Integer)
    
    acceptance_rate = Column(Float)
    
    contest_rating = Column(Float)
    contest_ranking = Column(Integer)
    contests_attended = Column(Integer, default=0)
    
    submission_count = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LeetCodeTopicStats(Base):
    __tablename__ = "leetcode_topic_stats"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    topic_name = Column(String(255), nullable=False, index=True)
    solved_count = Column(Integer, default=0)
    
    easy_count = Column(Integer, default=0)
    medium_count = Column(Integer, default=0)
    hard_count = Column(Integer, default=0)
    
    difficulty_breakdown = Column(JSON)  # Detailed breakdown
    assessment_status = Column(String(255))  # strong, moderate, weak, not_assessed
    assessment_reason = Column(Text)
    
    last_activity = Column(DateTime)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LeetCodeSubmission(Base):
    __tablename__ = "leetcode_submissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    submission_id = Column(String(255), index=True)
    problem_id = Column(String(255), nullable=False)
    problem_title = Column(String(255), nullable=False)
    problem_slug = Column(String(255))
    
    difficulty = Column(String(255))  # Easy, Medium, Hard
    topics = Column(JSON, default=list)  # Array of topic tags
    
    submission_status = Column(String(255))  # Accepted, Wrong Answer, etc.
    language = Column(String(255))
    runtime_ms = Column(Integer)
    memory_mb = Column(Float)
    
    submitted_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class LeetCodeAssessment(Base):
    __tablename__ = "leetcode_assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    overall_summary = Column(Text)
    coding_level = Column(String(255))  # beginner, intermediate, advanced, expert
    placement_readiness = Column(String(255))  # not_ready, partially_ready, ready, well_prepared
    
    strengths = Column(JSON)  # Array of strong topics with reasons
    weaknesses = Column(JSON)  # Array of weak topics with reasons
    recommendations = Column(JSON)  # Array of recommendations
    
    consistency_score = Column(Float)  # 0-100
    difficulty_balance_score = Column(Float)  # 0-100
    topic_coverage_score = Column(Float)  # 0-100
    
    created_at = Column(DateTime, default=datetime.utcnow)


class LeetCodeRoadmap(Base):
    __tablename__ = "leetcode_roadmaps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    title = Column(String(255), default="Personalized Coding Roadmap")
    roadmap_data = Column(JSON)  # Complete roadmap structure with weeks and problems
    progress_data = Column(JSON, default=dict)  # Problem completion tracking
    
    total_problems = Column(Integer, default=0)
    completed_problems = Column(Integer, default=0)
    
    target_weeks = Column(Integer)
    current_week = Column(Integer, default=1)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    created_time = Column(DateTime)  # When problem was solved
    submission_time = Column(DateTime)
    
    # Codeforces problem details
    tags = Column(JSON, default=list)  # ['dfs', 'bfs', 'dp', etc.]
    difficulty = Column(Integer)  # Codeforces difficulty rating
    contest_id = Column(Integer)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class CodeforcesContestParticipation(Base):
    __tablename__ = "codeforces_contest_participations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    contest_id = Column(Integer, nullable=False)
    contest_name = Column(String(255), nullable=False)
    
    rank = Column(Integer)
    rating_change = Column(Integer)
    old_rating = Column(Integer)
    new_rating = Column(Integer)
    
    participation_time = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)


# ===== GITHUB MODELS =====

class GitHubProfile(Base):
    __tablename__ = "github_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    
    github_username = Column(String(255), nullable=False, unique=True, index=True)
    github_id = Column(Integer, nullable=False, unique=True)
    
    access_token = Column(String(255), nullable=False)  # Encrypted token
    refresh_token = Column(String(255))
    token_expiry = Column(DateTime)
    
    name = Column(String(255))
    bio = Column(Text)
    avatar_url = Column(String(255))
    profile_url = Column(String(255))
    
    public_repos = Column(Integer, default=0)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    
    company = Column(String(255))
    location = Column(String(255))
    blog = Column(String(255))
    
    programming_languages = Column(JSON, default=list)  # ['Python', 'JavaScript', etc.]
    total_stars = Column(Integer, default=0)
    
    last_synced = Column(DateTime)
    is_connected = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubRepository(Base):
    __tablename__ = "github_repositories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    repo_id = Column(Integer, nullable=False)
    repo_name = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)  # owner/name
    
    description = Column(Text)
    url = Column(String(255), nullable=False)
    
    language = Column(String(255))  # Primary language
    languages = Column(JSON, default=list)  # All languages used
    
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    watchers = Column(Integer, default=0)
    
    is_fork = Column(Boolean, default=False)
    is_private = Column(Boolean, default=False)
    
    commits_count = Column(Integer, default=0)
    last_commit_date = Column(DateTime)
    
    topics = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubContribution(Base):
    __tablename__ = "github_contributions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    repo_id = Column(UUID(as_uuid=True), ForeignKey("github_repositories.id"), nullable=False)
    
    commits = Column(Integer, default=0)
    pull_requests = Column(Integer, default=0)
    issues = Column(Integer, default=0)
    
    contribution_date = Column(Date)
    
    created_at = Column(DateTime, default=datetime.utcnow)


# ===== TOPIC & SKILL ANALYSIS MODELS =====

class ProblemTopic(Base):
    __tablename__ = "problem_topics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Topic definition
    topic_name = Column(String(255), nullable=False, unique=True)  # 'Arrays', 'Trees', 'DP', etc.
    category = Column(String(255))  # 'Data Structures', 'Algorithms', etc.
    description = Column(Text)
    
    difficulty_level = Column(Integer, default=1)  # 1-5 scale
    
    created_at = Column(DateTime, default=datetime.utcnow)


class TopicPerformance(Base):
    __tablename__ = "topic_performance"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    topic_id = Column(UUID(as_uuid=True), ForeignKey("problem_topics.id"), nullable=False)
    
    problems_solved = Column(Integer, default=0)
    problems_attempted = Column(Integer, default=0)
    
    proficiency_level = Column(String(255), default="beginner")  # beginner, intermediate, advanced, expert
    proficiency_score = Column(Float, default=0.0)  # 0-100
    
    last_practice_date = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CodingRoadmap(Base):
    __tablename__ = "coding_roadmaps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    difficulty_level = Column(String(255))  # beginner, intermediate, advanced
    total_phases = Column(Integer, default=4)
    
    # Timing
    duration_days = Column(Integer)
    created_date = Column(DateTime, default=datetime.utcnow)
    start_date = Column(DateTime)
    target_completion_date = Column(DateTime)
    
    # Status
    status = Column(String(255), default="active")  # active, completed, abandoned
    is_active = Column(Boolean, default=True)
    
    # Analysis
    weak_topics = Column(JSON, default=list)  # Topics to focus on
    strong_topics = Column(JSON, default=list)  # Already proficient
    target_topics = Column(JSON, default=list)  # Topics to master
    
    # Metadata
    generated_by = Column(String(255), default="ai")  # ai or manual
    ai_reasoning = Column(Text)  # Why AI generated this roadmap
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    phases = relationship("RoadmapPhase", back_populates="roadmap", lazy="joined")


class RoadmapPhase(Base):
    __tablename__ = "roadmap_phases"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    roadmap_id = Column(UUID(as_uuid=True), ForeignKey("coding_roadmaps.id"), nullable=False)
    
    phase_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    duration_days = Column(Integer)
    weekly_hours = Column(Float)
    
    topics = Column(JSON, default=list)  # Topics to cover in this phase
    target_problems = Column(Integer)
    
    difficulty_range = Column(String(255))  # 'Easy', 'Easy-Medium', 'Medium', etc.
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    roadmap = relationship("CodingRoadmap", back_populates="phases")


class RoadmapProgress(Base):
    __tablename__ = "roadmap_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    roadmap_id = Column(UUID(as_uuid=True), ForeignKey("coding_roadmaps.id"), nullable=False)
    phase_id = Column(UUID(as_uuid=True), ForeignKey("roadmap_phases.id"), nullable=False)
    
    problems_completed = Column(Integer, default=0)
    problems_target = Column(Integer)
    
    phase_started = Column(DateTime)
    phase_completed = Column(DateTime)
    
    is_completed = Column(Boolean, default=False)
    completion_percentage = Column(Float, default=0.0)
    
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
