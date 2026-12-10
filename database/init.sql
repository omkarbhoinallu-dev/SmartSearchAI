-- SmartSearch AI - PostgreSQL + pgvector Initialization Script
-- Runs automatically via Docker entrypoint or manually with psql

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS candidate_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    headline VARCHAR(200),
    bio TEXT,
    experience_level VARCHAR(50) NOT NULL DEFAULT 'Entry',
    years_of_experience DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    education VARCHAR(255),
    preferred_roles JSONB NOT NULL DEFAULT '[]'::jsonb,
    preferred_locations JSONB NOT NULL DEFAULT '[]'::jsonb,
    expected_salary_min INTEGER,
    expected_salary_max INTEGER,
    salary_currency VARCHAR(10) NOT NULL DEFAULT 'USD',
    employment_type_preference VARCHAR(50) NOT NULL DEFAULT 'Full-time',
    work_mode_preference VARCHAR(50) NOT NULL DEFAULT 'Any',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS candidate_skills (
    id SERIAL PRIMARY KEY,
    candidate_id INTEGER NOT NULL REFERENCES candidate_profiles(id) ON DELETE CASCADE,
    skill_name VARCHAR(100) NOT NULL,
    proficiency VARCHAR(50) NOT NULL DEFAULT 'Intermediate',
    years DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    CONSTRAINT uq_candidate_skill UNIQUE (candidate_id, skill_name)
);

CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    company VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    required_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    experience_level VARCHAR(50) NOT NULL,
    min_years_experience DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    max_years_experience DOUBLE PRECISION,
    location VARCHAR(150) NOT NULL,
    salary_min INTEGER,
    salary_max INTEGER,
    salary_currency VARCHAR(10) NOT NULL DEFAULT 'USD',
    employment_type VARCHAR(50) NOT NULL,
    work_mode VARCHAR(50) NOT NULL,
    application_url VARCHAR(500) NOT NULL,
    posted_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_demo BOOLEAN NOT NULL DEFAULT TRUE,
    source VARCHAR(100) NOT NULL DEFAULT 'Demo Seed',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS job_embeddings (
    id SERIAL PRIMARY KEY,
    job_id INTEGER NOT NULL UNIQUE REFERENCES jobs(id) ON DELETE CASCADE,
    model_name VARCHAR(100) NOT NULL DEFAULT 'all-MiniLM-L6-v2',
    dimension INTEGER NOT NULL DEFAULT 384,
    embedding vector(384) NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS saved_jobs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_saved_job UNIQUE (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS applications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    status VARCHAR(50) NOT NULL DEFAULT 'applied',
    cover_note TEXT,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_application UNIQUE (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS search_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    query TEXT NOT NULL,
    search_mode VARCHAR(30) NOT NULL DEFAULT 'hybrid',
    filters JSONB NOT NULL DEFAULT '{}'::jsonb,
    results_count INTEGER NOT NULL DEFAULT 0,
    top_job_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    matched_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Relational Indexes
CREATE INDEX IF NOT EXISTS ix_jobs_title ON jobs(title);
CREATE INDEX IF NOT EXISTS ix_jobs_location ON jobs(location);
CREATE INDEX IF NOT EXISTS ix_jobs_work_mode ON jobs(work_mode);
CREATE INDEX IF NOT EXISTS ix_jobs_employment_type ON jobs(employment_type);
CREATE INDEX IF NOT EXISTS ix_jobs_experience_level ON jobs(experience_level);
CREATE INDEX IF NOT EXISTS ix_candidate_skills_skill_name ON candidate_skills(skill_name);
CREATE INDEX IF NOT EXISTS ix_search_history_user_id ON search_history(user_id);
CREATE INDEX IF NOT EXISTS ix_search_history_created_at ON search_history(created_at);

-- pgvector HNSW Cosine Similarity Index
CREATE INDEX IF NOT EXISTS ix_job_embeddings_vector_cosine
    ON job_embeddings USING hnsw (embedding vector_cosine_ops);
