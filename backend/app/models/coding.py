import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, JSON, Float, Boolean, Date
from sqlalchemy.orm import relationship
from app.db.base_class import Base, GUID


class CodingActivity(Base):
    __tablename__ = "coding_activities"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    platform = Column(String(255))
    problem_name = Column(String(255), nullable=False)
    problem_link = Column(String(255))
    problem_id = Column(String(255))
    difficulty = Column(String(255))
    topic = Column(String(255))
    tags = Column(JSON, default=list)
    status = Column(String(255))
    time_taken_minutes = Column(Integer)
    notes = Column(Text)
    solution_link = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Skill(Base):
    __tablename__ = "skills"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(255))
    proficiency = Column(String(255))
    years_experience = Column(Integer)
    verified = Column(String(255), default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CodeforcesProfile(Base):
    __tablename__ = "codeforces_profiles"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, unique=True)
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

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    submission_id = Column(String(255), nullable=False, index=True)
    problem_id = Column(String(255), nullable=False)
    problem_name = Column(String(255), nullable=False)
    problem_index = Column(String(255))
    programming_language = Column(String(255))
    verdict = Column(String(255))
    tags = Column(JSON, default=list)
    difficulty = Column(Integer)
    contest_id = Column(Integer)
    created_time = Column(DateTime)
    submission_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class CodeforcesContestParticipation(Base):
    __tablename__ = "codeforces_contest_participations"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    contest_id = Column(Integer, nullable=False)
    contest_name = Column(String(255), nullable=False)
    rank = Column(Integer)
    rating_change = Column(Integer)
    old_rating = Column(Integer)
    new_rating = Column(Integer)
    participation_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class LeetCodeProfile(Base):
    __tablename__ = "leetcode_profiles"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, unique=True)
    leetcode_username = Column(String(255), nullable=False, unique=True, index=True)
    profile_url = Column(String(255))
    real_name = Column(String(255))
    avatar_url = Column(String(255))
    ranking = Column(Integer)
    reputation = Column(Integer)
    is_connected = Column(Boolean, default=True)
    sync_status = Column(String(255), default="pending")
    last_synced_at = Column(DateTime)
    connected_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LeetCodeStatistics(Base):
    __tablename__ = "leetcode_statistics"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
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

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    topic_name = Column(String(255), nullable=False, index=True)
    solved_count = Column(Integer, default=0)
    easy_count = Column(Integer, default=0)
    medium_count = Column(Integer, default=0)
    hard_count = Column(Integer, default=0)
    difficulty_breakdown = Column(JSON)
    assessment_status = Column(String(255))
    assessment_reason = Column(Text)
    last_activity = Column(DateTime)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LeetCodeSubmission(Base):
    __tablename__ = "leetcode_submissions"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    submission_id = Column(String(255), index=True)
    problem_id = Column(String(255), nullable=False)
    problem_title = Column(String(255), nullable=False)
    problem_slug = Column(String(255))
    difficulty = Column(String(255))
    topics = Column(JSON, default=list)
    submission_status = Column(String(255))
    language = Column(String(255))
    runtime_ms = Column(Integer)
    memory_mb = Column(Float)
    submitted_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class LeetCodeAssessment(Base):
    __tablename__ = "leetcode_assessments"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    overall_summary = Column(Text)
    coding_level = Column(String(255))
    placement_readiness = Column(String(255))
    strengths = Column(JSON)
    weaknesses = Column(JSON)
    recommendations = Column(JSON)
    consistency_score = Column(Float)
    difficulty_balance_score = Column(Float)
    topic_coverage_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class LeetCodeRoadmap(Base):
    __tablename__ = "leetcode_roadmaps"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), default="Personalized Coding Roadmap")
    roadmap_data = Column(JSON)
    progress_data = Column(JSON, default=dict)
    total_problems = Column(Integer, default=0)
    completed_problems = Column(Integer, default=0)
    target_weeks = Column(Integer)
    current_week = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubProfile(Base):
    __tablename__ = "github_profiles"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, unique=True)
    github_username = Column(String(255), nullable=False, unique=True, index=True)
    github_id = Column(Integer, nullable=False, unique=True)
    access_token = Column(String(255), nullable=False)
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
    programming_languages = Column(JSON, default=list)
    total_stars = Column(Integer, default=0)
    last_synced = Column(DateTime)
    is_connected = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GitHubRepository(Base):
    __tablename__ = "github_repositories"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    repo_id = Column(Integer, nullable=False)
    repo_name = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    description = Column(Text)
    url = Column(String(255), nullable=False)
    language = Column(String(255))
    languages = Column(JSON, default=list)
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

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    repo_id = Column(GUID(), ForeignKey("github_repositories.id"), nullable=False)
    commits = Column(Integer, default=0)
    pull_requests = Column(Integer, default=0)
    issues = Column(Integer, default=0)
    contribution_date = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow)


class ProblemTopic(Base):
    __tablename__ = "problem_topics"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    topic_name = Column(String(255), nullable=False, unique=True)
    category = Column(String(255))
    description = Column(Text)
    difficulty_level = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class TopicPerformance(Base):
    __tablename__ = "topic_performance"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    topic_id = Column(GUID(), ForeignKey("problem_topics.id"), nullable=False)
    problems_solved = Column(Integer, default=0)
    problems_attempted = Column(Integer, default=0)
    proficiency_level = Column(String(255), default="beginner")
    proficiency_score = Column(Float, default=0.0)
    last_practice_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CodingRoadmap(Base):
    __tablename__ = "coding_roadmaps"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    difficulty_level = Column(String(255))
    total_phases = Column(Integer, default=4)
    duration_days = Column(Integer)
    created_date = Column(DateTime, default=datetime.utcnow)
    start_date = Column(DateTime)
    target_completion_date = Column(DateTime)
    status = Column(String(255), default="active")
    is_active = Column(Boolean, default=True)
    weak_topics = Column(JSON, default=list)
    strong_topics = Column(JSON, default=list)
    target_topics = Column(JSON, default=list)
    generated_by = Column(String(255), default="ai")
    ai_reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    phases = relationship("RoadmapPhase", back_populates="roadmap", lazy="joined")


class RoadmapPhase(Base):
    __tablename__ = "roadmap_phases"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    roadmap_id = Column(GUID(), ForeignKey("coding_roadmaps.id"), nullable=False)
    phase_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    duration_days = Column(Integer)
    weekly_hours = Column(Float)
    topics = Column(JSON, default=list)
    target_problems = Column(Integer)
    difficulty_range = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    roadmap = relationship("CodingRoadmap", back_populates="phases")


class RoadmapProgress(Base):
    __tablename__ = "roadmap_progress"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False)
    roadmap_id = Column(GUID(), ForeignKey("coding_roadmaps.id"), nullable=False)
    phase_id = Column(GUID(), ForeignKey("roadmap_phases.id"), nullable=False)
    problems_completed = Column(Integer, default=0)
    problems_target = Column(Integer)
    phase_started = Column(DateTime)
    phase_completed = Column(DateTime)
    is_completed = Column(Boolean, default=False)
    completion_percentage = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
