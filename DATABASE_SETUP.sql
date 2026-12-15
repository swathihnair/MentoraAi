-- ============================================================================
-- Mentora AI - Coding Workspace Database Setup
-- Database: Supabase PostgreSQL
-- This script creates all necessary tables and Row Level Security (RLS) policies
-- ============================================================================

-- ============================================================================
-- TABLE: coding_accounts
-- Description: Store connected coding platform accounts (LeetCode, etc.)
-- ============================================================================
CREATE TABLE IF NOT EXISTS coding_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    platform VARCHAR(50) NOT NULL,
    username VARCHAR(255) NOT NULL,
    
    connection_status VARCHAR(50) DEFAULT 'connected',
    last_synced_at TIMESTAMP,
    
    -- LeetCode specific data (cached)
    total_solved INTEGER DEFAULT 0,
    easy_solved INTEGER DEFAULT 0,
    medium_solved INTEGER DEFAULT 0,
    hard_solved INTEGER DEFAULT 0,
    acceptance_rate DECIMAL(5, 2),
    ranking INTEGER,
    
    -- Connection metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(student_id, platform, username)
);

CREATE INDEX IF NOT EXISTS idx_coding_accounts_student ON coding_accounts(student_id);
CREATE INDEX IF NOT EXISTS idx_coding_accounts_platform ON coding_accounts(platform);

-- Enable RLS for coding_accounts
ALTER TABLE coding_accounts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own coding accounts"
    ON coding_accounts FOR SELECT
    USING (student_id = auth.uid());

CREATE POLICY "Users can only insert their own coding accounts"
    ON coding_accounts FOR INSERT
    WITH CHECK (student_id = auth.uid());

CREATE POLICY "Users can only update their own coding accounts"
    ON coding_accounts FOR UPDATE
    USING (student_id = auth.uid())
    WITH CHECK (student_id = auth.uid());

CREATE POLICY "Users can only delete their own coding accounts"
    ON coding_accounts FOR DELETE
    USING (student_id = auth.uid());

-- ============================================================================
-- TABLE: problem_topics
-- Description: Catalog of coding topics (Arrays, Trees, DP, etc.)
-- ============================================================================
CREATE TABLE IF NOT EXISTS problem_topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_name VARCHAR(255) NOT NULL UNIQUE,
    category VARCHAR(100),
    description TEXT,
    difficulty_level INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for topic lookup
CREATE INDEX IF NOT EXISTS idx_problem_topics_name ON problem_topics(topic_name);

-- ============================================================================
-- TABLE: codeforces_profiles
-- Description: Store Codeforces user profiles
-- ============================================================================
CREATE TABLE IF NOT EXISTS codeforces_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    
    codeforces_handle VARCHAR(255) NOT NULL UNIQUE,
    codeforces_id INTEGER,
    
    rating INTEGER DEFAULT 0,
    max_rating INTEGER DEFAULT 0,
    rank VARCHAR(100),
    max_rank VARCHAR(100),
    
    problems_solved INTEGER DEFAULT 0,
    problems_attempted INTEGER DEFAULT 0,
    
    contribution INTEGER DEFAULT 0,
    friend_of_count INTEGER DEFAULT 0,
    
    avatar_url VARCHAR(500),
    organization VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100),
    
    last_synced TIMESTAMP,
    is_connected BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_codeforces_profiles_user ON codeforces_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_codeforces_profiles_handle ON codeforces_profiles(codeforces_handle);

-- Enable RLS for codeforces_profiles
ALTER TABLE codeforces_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own Codeforces profile"
    ON codeforces_profiles FOR SELECT
    USING (user_id = auth.uid());

CREATE POLICY "Users can only insert their own Codeforces profile"
    ON codeforces_profiles FOR INSERT
    WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can only update their own Codeforces profile"
    ON codeforces_profiles FOR UPDATE
    USING (user_id = auth.uid())
    WITH CHECK (user_id = auth.uid());

-- ============================================================================
-- TABLE: codeforces_submissions
-- Description: Store solved problems from Codeforces
-- ============================================================================
CREATE TABLE IF NOT EXISTS codeforces_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    submission_id VARCHAR(255) NOT NULL,
    problem_id VARCHAR(100) NOT NULL,
    problem_name VARCHAR(500) NOT NULL,
    problem_index VARCHAR(10),
    
    programming_language VARCHAR(100),
    verdict VARCHAR(100),
    
    created_time TIMESTAMP,
    submission_time TIMESTAMP,
    
    tags JSON DEFAULT '[]'::json,
    difficulty INTEGER,
    contest_id INTEGER,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, submission_id)
);

CREATE INDEX IF NOT EXISTS idx_codeforces_submissions_user ON codeforces_submissions(user_id);
CREATE INDEX IF NOT EXISTS idx_codeforces_submissions_verdict ON codeforces_submissions(verdict);

-- Enable RLS
ALTER TABLE codeforces_submissions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own submissions"
    ON codeforces_submissions FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: codeforces_contest_participations
-- Description: Store contest participation history
-- ============================================================================
CREATE TABLE IF NOT EXISTS codeforces_contest_participations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    contest_id INTEGER NOT NULL,
    contest_name VARCHAR(500) NOT NULL,
    
    rank INTEGER,
    rating_change INTEGER,
    old_rating INTEGER,
    new_rating INTEGER,
    
    participation_time TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, contest_id)
);

CREATE INDEX IF NOT EXISTS idx_codeforces_contests_user ON codeforces_contest_participations(user_id);

-- Enable RLS
ALTER TABLE codeforces_contest_participations ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own contest data"
    ON codeforces_contest_participations FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: github_profiles
-- Description: Store GitHub profile data
-- ============================================================================
CREATE TABLE IF NOT EXISTS github_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    
    github_username VARCHAR(255) NOT NULL UNIQUE,
    github_id INTEGER NOT NULL UNIQUE,
    
    access_token VARCHAR(1000) NOT NULL,
    refresh_token VARCHAR(1000),
    token_expiry TIMESTAMP,
    
    name VARCHAR(255),
    bio TEXT,
    avatar_url VARCHAR(500),
    profile_url VARCHAR(500),
    
    public_repos INTEGER DEFAULT 0,
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    
    company VARCHAR(255),
    location VARCHAR(255),
    blog VARCHAR(500),
    
    programming_languages JSON DEFAULT '[]'::json,
    total_stars INTEGER DEFAULT 0,
    
    last_synced TIMESTAMP,
    is_connected BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_github_profiles_user ON github_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_github_profiles_username ON github_profiles(github_username);

-- Enable RLS
ALTER TABLE github_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own GitHub profile"
    ON github_profiles FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: github_repositories
-- Description: Store GitHub repositories
-- ============================================================================
CREATE TABLE IF NOT EXISTS github_repositories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    repo_id INTEGER NOT NULL,
    repo_name VARCHAR(255) NOT NULL,
    full_name VARCHAR(500) NOT NULL,
    
    description TEXT,
    url VARCHAR(500) NOT NULL,
    
    language VARCHAR(100),
    languages JSON DEFAULT '[]'::json,
    
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    watchers INTEGER DEFAULT 0,
    
    is_fork BOOLEAN DEFAULT FALSE,
    is_private BOOLEAN DEFAULT FALSE,
    
    commits_count INTEGER DEFAULT 0,
    last_commit_date TIMESTAMP,
    
    topics JSON DEFAULT '[]'::json,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, repo_id)
);

CREATE INDEX IF NOT EXISTS idx_github_repos_user ON github_repositories(user_id);

-- Enable RLS
ALTER TABLE github_repositories ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own repositories"
    ON github_repositories FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: github_contributions
-- Description: Track contributions per repository
-- ============================================================================
CREATE TABLE IF NOT EXISTS github_contributions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    repo_id UUID NOT NULL REFERENCES github_repositories(id) ON DELETE CASCADE,
    
    commits INTEGER DEFAULT 0,
    pull_requests INTEGER DEFAULT 0,
    issues INTEGER DEFAULT 0,
    
    contribution_date DATE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_github_contributions_user ON github_contributions(user_id);
CREATE INDEX IF NOT EXISTS idx_github_contributions_repo ON github_contributions(repo_id);

-- Enable RLS
ALTER TABLE github_contributions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own contributions"
    ON github_contributions FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: topic_performance
-- Description: Track user's proficiency in each topic
-- ============================================================================
CREATE TABLE IF NOT EXISTS topic_performance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic_id UUID NOT NULL REFERENCES problem_topics(id) ON DELETE CASCADE,
    
    problems_solved INTEGER DEFAULT 0,
    problems_attempted INTEGER DEFAULT 0,
    
    proficiency_level VARCHAR(50) DEFAULT 'beginner',
    proficiency_score FLOAT DEFAULT 0.0,
    
    last_practice_date TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, topic_id)
);

CREATE INDEX IF NOT EXISTS idx_topic_performance_user ON topic_performance(user_id);
CREATE INDEX IF NOT EXISTS idx_topic_performance_topic ON topic_performance(topic_id);

-- Enable RLS
ALTER TABLE topic_performance ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own topic performance"
    ON topic_performance FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: coding_roadmaps
-- Description: Store generated learning roadmaps
-- ============================================================================
CREATE TABLE IF NOT EXISTS coding_roadmaps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    title VARCHAR(500) NOT NULL,
    description TEXT,
    
    difficulty_level VARCHAR(50),
    total_phases INTEGER DEFAULT 4,
    
    duration_days INTEGER,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    start_date TIMESTAMP,
    target_completion_date TIMESTAMP,
    
    status VARCHAR(50) DEFAULT 'active',
    is_active BOOLEAN DEFAULT TRUE,
    
    weak_topics JSON DEFAULT '[]'::json,
    strong_topics JSON DEFAULT '[]'::json,
    target_topics JSON DEFAULT '[]'::json,
    
    generated_by VARCHAR(50) DEFAULT 'ai',
    ai_reasoning TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_coding_roadmaps_user ON coding_roadmaps(user_id);
CREATE INDEX IF NOT EXISTS idx_coding_roadmaps_status ON coding_roadmaps(status);

-- Enable RLS
ALTER TABLE coding_roadmaps ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own roadmaps"
    ON coding_roadmaps FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- TABLE: roadmap_phases
-- Description: Individual phases in a roadmap
-- ============================================================================
CREATE TABLE IF NOT EXISTS roadmap_phases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    roadmap_id UUID NOT NULL REFERENCES coding_roadmaps(id) ON DELETE CASCADE,
    
    phase_number INTEGER NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    
    duration_days INTEGER,
    weekly_hours FLOAT,
    
    topics JSON DEFAULT '[]'::json,
    target_problems INTEGER,
    
    difficulty_range VARCHAR(100),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_roadmap_phases_roadmap ON roadmap_phases(roadmap_id);

-- ============================================================================
-- TABLE: roadmap_progress
-- Description: Track progress on roadmap phases
-- ============================================================================
CREATE TABLE IF NOT EXISTS roadmap_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    roadmap_id UUID NOT NULL REFERENCES coding_roadmaps(id) ON DELETE CASCADE,
    phase_id UUID NOT NULL REFERENCES roadmap_phases(id) ON DELETE CASCADE,
    
    problems_completed INTEGER DEFAULT 0,
    problems_target INTEGER,
    
    phase_started TIMESTAMP,
    phase_completed TIMESTAMP,
    
    is_completed BOOLEAN DEFAULT FALSE,
    completion_percentage FLOAT DEFAULT 0.0,
    
    notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, phase_id)
);

CREATE INDEX IF NOT EXISTS idx_roadmap_progress_user ON roadmap_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_roadmap_progress_roadmap ON roadmap_progress(roadmap_id);

-- Enable RLS
ALTER TABLE roadmap_progress ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can only view their own progress"
    ON roadmap_progress FOR SELECT
    USING (user_id = auth.uid());

-- ============================================================================
-- POPULATE problem_topics TABLE WITH DEFAULT TOPICS
-- ============================================================================
INSERT INTO problem_topics (topic_name, category, description, difficulty_level) VALUES
    ('Arrays', 'Data Structures', 'Fundamental array operations and algorithms', 1),
    ('Strings', 'Data Structures', 'String manipulation and pattern matching', 1),
    ('Hash Maps', 'Data Structures', 'Hash tables and key-value stores', 1),
    ('Sorting', 'Algorithms', 'Various sorting algorithms and their applications', 1),
    ('Searching', 'Algorithms', 'Linear and binary search techniques', 1),
    ('Linked Lists', 'Data Structures', 'Singly and doubly linked lists', 2),
    ('Stacks and Queues', 'Data Structures', 'Stack and queue data structures', 2),
    ('Recursion and Backtracking', 'Algorithms', 'Recursive problem solving and backtracking', 2),
    ('Binary Trees', 'Data Structures', 'Tree structures and traversal methods', 2),
    ('Binary Search', 'Algorithms', 'Binary search tree operations', 2),
    ('Graphs', 'Data Structures', 'Graph representations and algorithms', 3),
    ('Greedy Algorithms', 'Algorithms', 'Greedy problem solving approaches', 3),
    ('Dynamic Programming', 'Algorithms', 'Memoization and bottom-up approaches', 3),
    ('Heaps', 'Data Structures', 'Min and max heap operations', 3),
    ('Sorting Networks', 'Algorithms', 'Advanced sorting techniques', 3)
ON CONFLICT (topic_name) DO NOTHING;

-- ============================================================================
-- CREATE VIEWS FOR ANALYTICS
-- ============================================================================

-- View: User Coding Statistics
CREATE OR REPLACE VIEW user_coding_stats AS
SELECT
    u.id as user_id,
    COUNT(DISTINCT CASE WHEN cs.verdict = 'OK' THEN cs.submission_id END) as total_problems_solved,
    COUNT(DISTINCT CASE WHEN cs.verdict = 'OK' AND cs.difficulty <= 1500 THEN cs.submission_id END) as easy_solved,
    COUNT(DISTINCT CASE WHEN cs.verdict = 'OK' AND cs.difficulty > 1500 AND cs.difficulty <= 2500 THEN cs.submission_id END) as medium_solved,
    COUNT(DISTINCT CASE WHEN cs.verdict = 'OK' AND cs.difficulty > 2500 THEN cs.submission_id END) as hard_solved,
    COUNT(DISTINCT cs.submission_id) as total_submissions,
    ROUND(CAST(COUNT(DISTINCT CASE WHEN cs.verdict = 'OK' THEN cs.submission_id END) AS FLOAT) / 
          NULLIF(COUNT(DISTINCT cs.submission_id), 0) * 100, 2) as success_rate,
    COUNT(DISTINCT cp.contest_id) as contests_participated,
    COALESCE(cfp.rating, 0) as codeforces_rating,
    COALESCE(cfp.problems_solved, 0) as codeforces_problems_solved
FROM users u
LEFT JOIN codeforces_submissions cs ON u.id = cs.user_id
LEFT JOIN codeforces_contest_participations cp ON u.id = cp.user_id
LEFT JOIN codeforces_profiles cfp ON u.id = cfp.user_id
GROUP BY u.id, cfp.rating, cfp.problems_solved;

-- View: Topic Gap Analysis
CREATE OR REPLACE VIEW topic_gap_analysis AS
SELECT
    u.id as user_id,
    pt.topic_name,
    COALESCE(tp.problems_solved, 0) as problems_solved,
    COALESCE(tp.proficiency_score, 0) as proficiency_score,
    COALESCE(tp.proficiency_level, 'beginner') as proficiency_level,
    CASE
        WHEN COALESCE(tp.proficiency_score, 0) < 40 THEN 'high'
        WHEN COALESCE(tp.proficiency_score, 0) < 70 THEN 'medium'
        ELSE 'low'
    END as improvement_priority
FROM users u
CROSS JOIN problem_topics pt
LEFT JOIN topic_performance tp ON u.id = tp.user_id AND pt.id = tp.topic_id;

-- ============================================================================
-- SUCCESS MESSAGE
-- ============================================================================
-- All tables and policies have been created successfully!
-- You can now run your FastAPI application and it will work with this schema.
