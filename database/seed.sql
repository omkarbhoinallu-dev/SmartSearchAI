-- SmartSearch AI - Demo Seed SQL (PostgreSQL)
-- Note: Job embeddings are generated automatically by Python startup seeding
-- using SentenceTransformers (all-MiniLM-L6-v2, 384 dims) via app.database.seed.seed_database().
-- This SQL script provides sample non-vector demo job rows if seeding manually via psql.

INSERT INTO jobs (
    title, company, description, required_skills, experience_level,
    min_years_experience, max_years_experience, location,
    salary_min, salary_max, salary_currency, employment_type,
    work_mode, application_url, is_demo, source
)
SELECT
    'Python & Machine Learning Developer',
    'NeuralPulse Labs (Demo)',
    'Build predictive analytics, recommendation systems, and NLP pipelines in Python using Scikit-learn, PyTorch, FastAPI, and PostgreSQL.',
    '["Python", "Machine Learning", "Scikit-learn", "PyTorch", "FastAPI", "PostgreSQL"]'::jsonb,
    'Junior', 1.0, 3.0, 'Bengaluru, India',
    14000, 22000, 'USD', 'Full-time', 'Hybrid',
    'https://example.com/demo-jobs/python-ml-developer', TRUE, 'Demo SQL Seed'
WHERE NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'Python & Machine Learning Developer');

INSERT INTO jobs (
    title, company, description, required_skills, experience_level,
    min_years_experience, max_years_experience, location,
    salary_min, salary_max, salary_currency, employment_type,
    work_mode, application_url, is_demo, source
)
SELECT
    'Software Engineering Intern (Backend & AI)',
    'PuneTech Innovations (Demo)',
    'Entry-level software engineering internship in Pune for computer science students and fresh graduates working with Python, FastAPI, SQL, and Git.',
    '["Python", "FastAPI", "SQL", "Git", "REST APIs", "Testing"]'::jsonb,
    'Entry', 0.0, 1.0, 'Pune, India',
    4000, 6500, 'USD', 'Internship', 'On-site',
    'https://example.com/demo-jobs/pune-swe-intern', TRUE, 'Demo SQL Seed'
WHERE NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'Software Engineering Intern (Backend & AI)');
