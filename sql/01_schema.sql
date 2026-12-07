CREATE TABLE IF NOT EXISTS companies (
    company_id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) UNIQUE NOT NULL,
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS jobs (
    job_id VARCHAR(64) PRIMARY KEY,
    company_id INTEGER REFERENCES companies(company_id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    search_category VARCHAR(100) NOT NULL,
    location_city VARCHAR(120),
    location_province VARCHAR(120),
    is_remote BOOLEAN NOT NULL DEFAULT FALSE,
    salary_min NUMERIC(12, 2),
    salary_max NUMERIC(12, 2),
    contract_type VARCHAR(80),
    redirect_url TEXT,
    created_at TIMESTAMPTZ,
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS job_skills (
    job_id VARCHAR(64) REFERENCES jobs(job_id) ON DELETE CASCADE,
    skill_name VARCHAR(80) NOT NULL,
    PRIMARY KEY (job_id, skill_name)
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id SERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ NOT NULL,
    finished_at TIMESTAMPTZ,
    records_fetched INTEGER NOT NULL DEFAULT 0,
    records_upserted INTEGER NOT NULL DEFAULT 0,
    status VARCHAR(30) NOT NULL,
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_jobs_category ON jobs(search_category);
CREATE INDEX IF NOT EXISTS idx_jobs_province ON jobs(location_province);
CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at);
CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills(skill_name);
