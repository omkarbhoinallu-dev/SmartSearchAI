from datetime import datetime, timedelta, timezone
from typing import List

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.application import Application
from app.models.candidate import CandidateProfile, CandidateSkill
from app.models.job import Job
from app.models.saved_job import SavedJob
from app.models.search_history import SearchHistory
from app.models.user import User
from app.services.job_ingestion import JobIngestionService


def get_demo_jobs_data() -> List[dict]:
    now = datetime.now(timezone.utc)
    return [
        {
            "title": "Python & Machine Learning Developer",
            "company": "NeuralPulse Labs (Demo)",
            "description": (
                "Join our applied AI engineering team building predictive analytics, recommendation systems, "
                "and NLP pipelines in Python. You will train scikit-learn and PyTorch models, expose inference "
                "services with FastAPI, and optimize data workflows with Pandas and PostgreSQL."
            ),
            "required_skills": ["Python", "Machine Learning", "Scikit-learn", "PyTorch", "FastAPI", "PostgreSQL", "Pandas"],
            "experience_level": "Junior",
            "min_years_experience": 1.0,
            "max_years_experience": 3.0,
            "location": "Bengaluru, India",
            "salary_min": 14000,
            "salary_max": 22000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/python-ml-developer",
            "posted_date": now - timedelta(days=1),
        },
        {
            "title": "Software Engineering Intern (Backend & AI)",
            "company": "PuneTech Innovations (Demo)",
            "description": (
                "Entry-level software engineering internship in Pune designed for computer science students and "
                "fresh graduates. Work with mentors to build REST APIs using Python and FastAPI, write clean SQL queries, "
                "and contribute to automated testing with Pytest and Git."
            ),
            "required_skills": ["Python", "FastAPI", "SQL", "Git", "REST APIs", "Testing"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 1.0,
            "location": "Pune, India",
            "salary_min": 4000,
            "salary_max": 6500,
            "salary_currency": "USD",
            "employment_type": "Internship",
            "work_mode": "On-site",
            "application_url": "https://example.com/demo-jobs/pune-swe-intern",
            "posted_date": now - timedelta(days=2),
        },
        {
            "title": "Entry-Level Full-Stack Engineering Intern",
            "company": "CloudBridge Systems (Demo)",
            "description": (
                "6-month software engineering internship in Pune for aspiring full-stack developers. Build interactive "
                "React and TypeScript user interfaces, connect them to Python APIs, and learn relational database design "
                "with PostgreSQL and Docker."
            ),
            "required_skills": ["React", "TypeScript", "Python", "PostgreSQL", "Docker", "Git"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 1.0,
            "location": "Pune, India",
            "salary_min": 3800,
            "salary_max": 6000,
            "salary_currency": "USD",
            "employment_type": "Internship",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/pune-fullstack-intern",
            "posted_date": now - timedelta(days=1),
        },
        {
            "title": "Senior Full-Stack Engineer (React, FastAPI & PostgreSQL)",
            "company": "Veloce Cloud (Demo)",
            "description": (
                "100% remote full-stack role building a modern SaaS analytics platform. Own end-to-end features using "
                "React, TypeScript, Tailwind CSS on the frontend and high-throughput FastAPI microservices backed by "
                "PostgreSQL and pgvector on the backend."
            ),
            "required_skills": ["React", "FastAPI", "PostgreSQL", "TypeScript", "Tailwind CSS", "pgvector", "Docker"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "Remote (Global)",
            "salary_min": 85000,
            "salary_max": 125000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/remote-react-fastapi-postgres",
            "posted_date": now - timedelta(days=2),
        },
        {
            "title": "Remote Full-Stack Python & React Developer",
            "company": "Synthetix Data (Demo)",
            "description": (
                "Fully remote engineering position focusing on developer productivity tools. Tech stack includes React, "
                "FastAPI, SQLAlchemy, PostgreSQL, Redis, and AWS. Strong emphasis on clean API contracts and responsive UI."
            ),
            "required_skills": ["React", "FastAPI", "PostgreSQL", "Python", "SQLAlchemy", "Redis", "AWS"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "Remote (India / EMEA)",
            "salary_min": 60000,
            "salary_max": 95000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/remote-python-react-dev",
            "posted_date": now - timedelta(days=3),
        },
        {
            "title": "Associate AI Engineer (Fresh Graduate)",
            "company": "CogniSpark AI (Demo)",
            "description": (
                "Designed specifically for fresh graduates passionate about artificial intelligence and NLP. You will build "
                "semantic search pipelines using Sentence Transformers, Hugging Face models, RAG architectures, and Python, "
                "collaborating closely with senior ML researchers."
            ),
            "required_skills": ["Python", "Sentence Transformers", "Hugging Face", "LLMs", "RAG", "Machine Learning", "Vector Databases"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 1.5,
            "location": "Bengaluru, India",
            "salary_min": 12000,
            "salary_max": 18000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/associate-ai-engineer-fresher",
            "posted_date": now - timedelta(days=1),
        },
        {
            "title": "Junior AI & NLP Engineer",
            "company": "Lexicon Analytics (Demo)",
            "description": (
                "Great opportunity for recent graduates or junior engineers with strong Python and machine learning fundamentals. "
                "Work on document embeddings, vector similarity retrieval, FastAPI inference APIs, and prompt evaluation."
            ),
            "required_skills": ["Python", "Natural Language Processing", "Machine Learning", "PyTorch", "FastAPI", "pgvector"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 2.0,
            "location": "Remote",
            "salary_min": 45000,
            "salary_max": 70000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/junior-ai-nlp-engineer",
            "posted_date": now - timedelta(days=4),
        },
        {
            "title": "Machine Learning Engineer - Recommendation Systems",
            "company": "StreamMatrix (Demo)",
            "description": (
                "Build real-time ranking and retrieval models for millions of users. Leverage Python, PyTorch, TensorFlow, "
                "Apache Spark, and vector search infrastructure to personalize content feeds."
            ),
            "required_skills": ["Python", "Machine Learning", "PyTorch", "TensorFlow", "Apache Spark", "MLOps"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "San Francisco, CA",
            "salary_min": 135000,
            "salary_max": 175000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/ml-engineer-recsys",
            "posted_date": now - timedelta(days=5),
        },
        {
            "title": "AI / Machine Learning Intern",
            "company": "DataWeave Pune (Demo)",
            "description": (
                "Paid ML internship in Pune for final-year engineering students and fresh graduates. Assist in dataset curation, "
                "text embedding experiments, model evaluation, and building Python microservice prototypes."
            ),
            "required_skills": ["Python", "Machine Learning", "Pandas", "NumPy", "Scikit-learn", "Hugging Face"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 1.0,
            "location": "Pune, India",
            "salary_min": 3500,
            "salary_max": 5500,
            "salary_currency": "USD",
            "employment_type": "Internship",
            "work_mode": "On-site",
            "application_url": "https://example.com/demo-jobs/pune-ai-ml-intern",
            "posted_date": now - timedelta(days=3),
        },
        {
            "title": "Backend Python Developer (FastAPI & PostgreSQL)",
            "company": "FinLedger Core (Demo)",
            "description": (
                "Architect reliable financial ledger APIs in Python and FastAPI. Design PostgreSQL schemas, Alembic migrations, "
                "Redis caching layers, and comprehensive Pytest suites in a fast-paced fintech team."
            ),
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Alembic", "Redis", "Testing"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 4.0,
            "location": "Mumbai, India",
            "salary_min": 18000,
            "salary_max": 28000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/backend-python-fastapi",
            "posted_date": now - timedelta(days=4),
        },
        {
            "title": "Frontend React & TypeScript Engineer",
            "company": "PixelCraft Studio (Demo)",
            "description": (
                "Craft sleek, accessible SaaS dashboards inspired by Linear and Vercel. Deep expertise in React, TypeScript, "
                "Tailwind CSS, Data Visualization, and modern state management required."
            ),
            "required_skills": ["React", "TypeScript", "Tailwind CSS", "JavaScript", "Data Visualization", "REST APIs"],
            "experience_level": "Junior",
            "min_years_experience": 1.0,
            "max_years_experience": 3.0,
            "location": "Remote",
            "salary_min": 55000,
            "salary_max": 82000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/frontend-react-ts",
            "posted_date": now - timedelta(days=2),
        },
        {
            "title": "Generative AI & RAG Solutions Engineer",
            "company": "VectraMind AI (Demo)",
            "description": (
                "Build enterprise knowledge search assistants using LLMs, RAG, LangChain, LangGraph, and pgvector. "
                "Design hybrid dense+sparse retrieval pipelines and deploy containerized Python services on AWS."
            ),
            "required_skills": ["Python", "Generative AI", "LLMs", "RAG", "LangChain", "LangGraph", "pgvector", "AWS"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "New York, NY",
            "salary_min": 140000,
            "salary_max": 185000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/genai-rag-engineer",
            "posted_date": now - timedelta(days=1),
        },
        {
            "title": "Data Engineer (Python, Spark & Airflow)",
            "company": "StreamLine Analytics (Demo)",
            "description": (
                "Design scalable ETL/ELT pipelines ingesting terabytes of event data into cloud warehouses. Tech stack "
                "includes Python, Apache Spark, Apache Kafka, Airflow, PostgreSQL, and GCP BigQuery."
            ),
            "required_skills": ["Python", "Data Engineering", "Apache Spark", "Apache Kafka", "Airflow", "PostgreSQL", "GCP"],
            "experience_level": "Mid",
            "min_years_experience": 3.0,
            "max_years_experience": 6.0,
            "location": "Hyderabad, India",
            "salary_min": 22000,
            "salary_max": 34000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/data-engineer-spark",
            "posted_date": now - timedelta(days=6),
        },
        {
            "title": "Graduate Software Engineer - Platform & APIs",
            "company": "ApexNova Tech (Demo)",
            "description": (
                "New grad rotational program for B.Tech/M.Tech graduates. Contribute to Python and Node.js backend services, "
                "PostgreSQL databases, Docker containers, and CI/CD automation."
            ),
            "required_skills": ["Python", "Node.js", "PostgreSQL", "Docker", "CI/CD", "REST APIs"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 1.0,
            "location": "Pune, India",
            "salary_min": 9000,
            "salary_max": 14000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/grad-swe-pune",
            "posted_date": now - timedelta(days=3),
        },
        {
            "title": "Senior MLOps & Platform Engineer",
            "company": "ScaleForge AI (Demo)",
            "description": (
                "Own model serving infrastructure, GPU autoscaling, CI/CD for ML pipelines, and observability. "
                "Experience with Kubernetes, Docker, Python, PyTorch, AWS, and MLOps tooling required."
            ),
            "required_skills": ["MLOps", "Kubernetes", "Docker", "Python", "PyTorch", "AWS", "CI/CD"],
            "experience_level": "Senior",
            "min_years_experience": 5.0,
            "max_years_experience": 9.0,
            "location": "Remote (US/EU)",
            "salary_min": 160000,
            "salary_max": 210000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/senior-mlops-engineer",
            "posted_date": now - timedelta(days=7),
        },
        {
            "title": "Computer Vision Research Engineer",
            "company": "OptiSight Robotics (Demo)",
            "description": (
                "Develop real-time object detection, segmentation, and depth estimation pipelines for autonomous inspection "
                "drones using PyTorch, Computer Vision, C++, and Docker."
            ),
            "required_skills": ["Computer Vision", "PyTorch", "Python", "Deep Learning", "C++", "Docker"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "Boston, MA",
            "salary_min": 130000,
            "salary_max": 165000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "On-site",
            "application_url": "https://example.com/demo-jobs/cv-research-engineer",
            "posted_date": now - timedelta(days=5),
        },
        {
            "title": "Junior Python & Django Web Developer",
            "company": "CivicFlow Digital (Demo)",
            "description": (
                "Build public-sector workflow portals using Python, Django, PostgreSQL, and React. Ideal for junior "
                "developers with 0-2 years of experience looking for strong mentorship."
            ),
            "required_skills": ["Python", "Django", "PostgreSQL", "React", "HTML/CSS", "Git"],
            "experience_level": "Junior",
            "min_years_experience": 0.5,
            "max_years_experience": 2.0,
            "location": "London, UK",
            "salary_min": 48000,
            "salary_max": 64000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/junior-django-dev",
            "posted_date": now - timedelta(days=6),
        },
        {
            "title": "Contract AI Search & Vector DB Consultant",
            "company": "SearchCraft Advisory (Demo)",
            "description": (
                "3-month remote contract helping SaaS clients migrate keyword search to semantic vector search using "
                "Sentence Transformers, pgvector, PostgreSQL, and FastAPI."
            ),
            "required_skills": ["Sentence Transformers", "pgvector", "PostgreSQL", "FastAPI", "Python", "Vector Databases"],
            "experience_level": "Senior",
            "min_years_experience": 4.0,
            "max_years_experience": 8.0,
            "location": "Remote",
            "salary_min": 90000,
            "salary_max": 130000,
            "salary_currency": "USD",
            "employment_type": "Contract",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/contract-ai-search",
            "posted_date": now - timedelta(days=2),
        },
        {
            "title": "Cloud DevOps & SRE Engineer",
            "company": "AetherGrid Systems (Demo)",
            "description": (
                "Automate Kubernetes clusters, Terraform infrastructure, and GitHub Actions CI/CD pipelines. Ensure high "
                "availability across AWS and Linux production environments."
            ),
            "required_skills": ["Kubernetes", "Docker", "AWS", "CI/CD", "Linux", "Python"],
            "experience_level": "Mid",
            "min_years_experience": 3.0,
            "max_years_experience": 6.0,
            "location": "Austin, TX",
            "salary_min": 125000,
            "salary_max": 160000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/cloud-devops-sre",
            "posted_date": now - timedelta(days=8),
        },
        {
            "title": "Data Scientist - NLP & Text Analytics",
            "company": "InsightPulse AI (Demo)",
            "description": (
                "Apply statistical modeling, Natural Language Processing, and transformer embeddings to extract insights "
                "from customer feedback. Strong Python, Pandas, Scikit-learn, and SQL background expected."
            ),
            "required_skills": ["Python", "Natural Language Processing", "Machine Learning", "Pandas", "Scikit-learn", "SQL"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 4.0,
            "location": "Seattle, WA",
            "salary_min": 120000,
            "salary_max": 155000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/data-scientist-nlp",
            "posted_date": now - timedelta(days=4),
        },
        {
            "title": "Part-Time AI Research Assistant",
            "company": "OpenMind Labs (Demo)",
            "description": (
                "Flexible remote part-time role suitable for graduate students exploring LLM evaluation, embedding models, "
                "and reproducible ML benchmarks in PyTorch and Python."
            ),
            "required_skills": ["Python", "PyTorch", "LLMs", "Hugging Face", "Machine Learning"],
            "experience_level": "Entry",
            "min_years_experience": 0.0,
            "max_years_experience": 2.0,
            "location": "Remote",
            "salary_min": 25000,
            "salary_max": 38000,
            "salary_currency": "USD",
            "employment_type": "Part-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/parttime-ai-research",
            "posted_date": now - timedelta(days=5),
        },
        {
            "title": "Full-Stack Next.js & TypeScript Developer",
            "company": "LaunchPad SaaS (Demo)",
            "description": (
                "Build customer-facing SaaS workflows with Next.js, React, TypeScript, Tailwind CSS, GraphQL, and PostgreSQL. "
                "Work directly with product designers to ship polished user experiences."
            ),
            "required_skills": ["Next.js", "React", "TypeScript", "Tailwind CSS", "GraphQL", "PostgreSQL"],
            "experience_level": "Mid",
            "min_years_experience": 2.0,
            "max_years_experience": 5.0,
            "location": "Berlin, Germany",
            "salary_min": 68000,
            "salary_max": 92000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/nextjs-ts-developer",
            "posted_date": now - timedelta(days=3),
        },
        {
            "title": "Backend Go & Microservices Engineer",
            "company": "VelocityPay (Demo)",
            "description": (
                "Build low-latency payment processing microservices in Go, PostgreSQL, Redis, Apache Kafka, and Kubernetes. "
                "Focus on fault tolerance, observability, and distributed systems architecture."
            ),
            "required_skills": ["Go", "Microservices", "PostgreSQL", "Redis", "Apache Kafka", "Kubernetes"],
            "experience_level": "Senior",
            "min_years_experience": 4.0,
            "max_years_experience": 8.0,
            "location": "Singapore",
            "salary_min": 110000,
            "salary_max": 150000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "application_url": "https://example.com/demo-jobs/backend-go-microservices",
            "posted_date": now - timedelta(days=9),
        },
        {
            "title": "Software Engineer - AI Product Integration",
            "company": "FlowStack AI (Demo)",
            "description": (
                "Bridge frontend product experiences and AI backends. Use React, TypeScript, Python, FastAPI, LLMs, and "
                "PostgreSQL to ship intelligent workflow automations for modern teams."
            ),
            "required_skills": ["Python", "FastAPI", "React", "TypeScript", "LLMs", "PostgreSQL", "Generative AI"],
            "experience_level": "Junior",
            "min_years_experience": 1.0,
            "max_years_experience": 3.0,
            "location": "Remote",
            "salary_min": 65000,
            "salary_max": 95000,
            "salary_currency": "USD",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "application_url": "https://example.com/demo-jobs/swe-ai-product",
            "posted_date": now - timedelta(days=1),
        },
    ]


def seed_database(db: Session) -> None:
    """Idempotently seed demo jobs (with real embeddings) and a demo candidate user."""
    existing_jobs = db.query(Job).count()
    created_jobs: List[Job] = []
    if existing_jobs == 0:
        ingestion = JobIngestionService()
        created_jobs = ingestion.ingest_jobs(
            db=db,
            jobs_payload=get_demo_jobs_data(),
            is_demo=True,
            source="Demo Seed Dataset",
        )
    else:
        created_jobs = db.query(Job).order_by(Job.id.asc()).all()

    demo_email = "demo@smartsearch.ai"
    demo_user = db.query(User).filter(User.email == demo_email).first()
    if not demo_user:
        demo_user = User(
            email=demo_email,
            hashed_password=get_password_hash("DemoPass123!"),
            full_name="Aarav Sharma",
            is_active=True,
        )
        db.add(demo_user)
        db.flush()

        profile = CandidateProfile(
            user_id=demo_user.id,
            headline="Aspiring AI & Full-Stack Python Engineer",
            bio=(
                "Computer Science graduate passionate about semantic search, NLP, FastAPI backends, "
                "and modern React interfaces."
            ),
            experience_level="Entry",
            years_of_experience=1.0,
            education="B.Tech in Computer Science & Engineering",
            preferred_roles=["AI Engineer", "Python Developer", "Full-Stack Developer"],
            preferred_locations=["Pune", "Bengaluru", "Remote"],
            expected_salary_min=45000,
            expected_salary_max=90000,
            salary_currency="USD",
            employment_type_preference="Full-time",
            work_mode_preference="Remote",
        )
        db.add(profile)
        db.flush()

        demo_skills = [
            ("Python", "Advanced", 2.5),
            ("Machine Learning", "Intermediate", 1.5),
            ("FastAPI", "Intermediate", 1.5),
            ("React", "Intermediate", 1.5),
            ("PostgreSQL", "Intermediate", 1.5),
            ("TypeScript", "Intermediate", 1.0),
            ("Sentence Transformers", "Intermediate", 1.0),
            ("Docker", "Beginner", 0.5),
        ]
        for name, prof, yrs in demo_skills:
            db.add(
                CandidateSkill(
                    candidate_id=profile.id,
                    skill_name=name,
                    proficiency=prof,
                    years=yrs,
                )
            )

        if len(created_jobs) >= 6:
            db.add(SavedJob(user_id=demo_user.id, job_id=created_jobs[0].id, notes="Strong Python + ML match"))
            db.add(SavedJob(user_id=demo_user.id, job_id=created_jobs[3].id, notes="Great remote React/FastAPI stack"))
            db.add(SavedJob(user_id=demo_user.id, job_id=created_jobs[5].id, notes="Fresh grad AI engineer role"))

            db.add(
                Application(
                    user_id=demo_user.id,
                    job_id=created_jobs[1].id,
                    status="interviewing",
                    cover_note="Interested in backend FastAPI mentorship in Pune.",
                )
            )
            db.add(
                Application(
                    user_id=demo_user.id,
                    job_id=created_jobs[5].id,
                    status="applied",
                    cover_note="Built semantic search engine with all-MiniLM-L6-v2 and pgvector.",
                )
            )

        sample_searches = [
            ("I want a Python developer job with machine learning skills.", "hybrid", ["Python", "Machine Learning", "PyTorch"]),
            ("Remote jobs requiring React, FastAPI and PostgreSQL.", "hybrid", ["React", "FastAPI", "PostgreSQL"]),
            ("AI engineer roles suitable for fresh graduates.", "semantic", ["Python", "LLMs", "Sentence Transformers"]),
        ]
        for q, mode, skills in sample_searches:
            db.add(
                SearchHistory(
                    user_id=demo_user.id,
                    query=q,
                    search_mode=mode,
                    filters={},
                    results_count=5,
                    top_job_ids=[j.id for j in created_jobs[:3]],
                    matched_skills=skills,
                )
            )

        db.commit()
