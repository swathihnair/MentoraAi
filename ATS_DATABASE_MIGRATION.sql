-- ATS Resume Analyzer Database Migration
-- Run this to set up tables for ATS functionality

-- Table: ats_analyses
-- Stores ATS analysis results for each resume vs job description comparison
CREATE TABLE IF NOT EXISTS ats_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Resume and Job Description
    original_resume_path VARCHAR NOT NULL,  -- Supabase storage path
    job_description TEXT NOT NULL,
    target_role VARCHAR,
    
    -- ATS Scores (0-100)
    ats_compatibility_score FLOAT,
    job_match_score FLOAT,
    technical_skills_match FLOAT,
    experience_relevance FLOAT,
    education_relevance FLOAT,
    
    -- Analysis Results
    missing_keywords JSONB DEFAULT '[]'::jsonb,
    found_keywords JSONB DEFAULT '[]'::jsonb,
    missing_skills JSONB DEFAULT '[]'::jsonb,
    found_skills JSONB DEFAULT '[]'::jsonb,
    formatting_issues JSONB DEFAULT '[]'::jsonb,
    
    -- Full analysis data
    analysis_data JSONB,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_ats_analyses_user_id ON ats_analyses(user_id);
CREATE INDEX idx_ats_analyses_created_at ON ats_analyses(created_at DESC);

-- Table: ats_suggestions
-- Stores AI-generated suggestions for resume improvement
CREATE TABLE IF NOT EXISTS ats_suggestions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES ats_analyses(id) ON DELETE CASCADE,
    
    -- Suggestion details
    section VARCHAR NOT NULL,  -- professional_summary, technical_skills, experience, education, achievements, grammar, keywords
    priority VARCHAR DEFAULT 'medium',  -- high, medium, low
    
    -- Content
    original_text TEXT,  -- Original text from resume
    suggested_text TEXT NOT NULL,  -- AI-improved text
    
    reasoning TEXT,  -- Why this change is suggested
    is_accepted BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_analysis_id FOREIGN KEY (analysis_id) REFERENCES ats_analyses(id) ON DELETE CASCADE
);

CREATE INDEX idx_ats_suggestions_analysis_id ON ats_suggestions(analysis_id);
CREATE INDEX idx_ats_suggestions_is_accepted ON ats_suggestions(is_accepted);

-- Table: corrected_resumes
-- Stores the final corrected resume after accepting suggestions
CREATE TABLE IF NOT EXISTS corrected_resumes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL UNIQUE REFERENCES ats_analyses(id) ON DELETE CASCADE,
    
    -- Corrected content
    corrected_text TEXT,  -- Plain text version
    corrected_data JSONB,  -- Structured resume data
    
    -- Files
    pdf_path VARCHAR,  -- Supabase storage path to PDF
    docx_path VARCHAR,  -- Supabase storage path to DOCX
    
    -- Metadata
    is_final BOOLEAN DEFAULT FALSE,
    download_count INTEGER DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_analysis_id FOREIGN KEY (analysis_id) REFERENCES ats_analyses(id) ON DELETE CASCADE
);

CREATE INDEX idx_corrected_resumes_analysis_id ON corrected_resumes(analysis_id);

-- Table: ats_feedback
-- Optional: Store user feedback on suggestion quality
CREATE TABLE IF NOT EXISTS ats_feedback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES ats_analyses(id) ON DELETE CASCADE,
    
    overall_rating INTEGER,  -- 1-5 stars
    was_helpful BOOLEAN,
    improvements_made TEXT,
    feedback TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_analysis_id FOREIGN KEY (analysis_id) REFERENCES ats_analyses(id) ON DELETE CASCADE
);

-- Note: For SQLite (local development), use this instead:
/*
CREATE TABLE IF NOT EXISTS ats_analyses (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    original_resume_path TEXT NOT NULL,
    job_description TEXT NOT NULL,
    target_role TEXT,
    ats_compatibility_score REAL,
    job_match_score REAL,
    technical_skills_match REAL,
    experience_relevance REAL,
    education_relevance REAL,
    missing_keywords TEXT DEFAULT '[]',
    found_keywords TEXT DEFAULT '[]',
    missing_skills TEXT DEFAULT '[]',
    found_skills TEXT DEFAULT '[]',
    formatting_issues TEXT DEFAULT '[]',
    analysis_data TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ats_suggestions (
    id TEXT PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    section TEXT NOT NULL,
    priority TEXT DEFAULT 'medium',
    original_text TEXT,
    suggested_text TEXT NOT NULL,
    reasoning TEXT,
    is_accepted BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ats_analyses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS corrected_resumes (
    id TEXT PRIMARY KEY,
    analysis_id TEXT NOT NULL UNIQUE,
    corrected_text TEXT,
    corrected_data TEXT,
    pdf_path TEXT,
    docx_path TEXT,
    is_final BOOLEAN DEFAULT 0,
    download_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES ats_analyses(id) ON DELETE CASCADE
);
*/
