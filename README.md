# SmartSearch AI — Semantic Job Search Engine

SmartSearch AI is a full-stack, AI-powered job discovery platform built with **FastAPI**, **React + TypeScript**, **Sentence Transformers (`all-MiniLM-L6-v2`)**, and **PostgreSQL + pgvector**. It enables candidates to search for opportunities using natural language intent, inspect transparent 0–100 hybrid match breakdowns, track applications, and explore skill analytics.

> **Demo Data Notice:** All seeded job listings are clearly labeled as demo postings (`is_demo=True`, `example.com` application URLs) for portfolio and testing purposes.

---

## Key Features

- **Natural Language Semantic Search**: Understands conversational queries such as:
  - *"I want a Python developer job with machine learning skills."*
  - *"Find entry-level software engineering internships in Pune."*
  - *"Remote jobs requiring React, FastAPI and PostgreSQL."*
  - *"AI engineer roles suitable for fresh graduates."*
- **Vector Embeddings & Similarity Retrieval**: Generates 384-dimensional normalized embeddings via `all-MiniLM-L6-v2` and executes cosine distance retrieval in PostgreSQL via `pgvector` HNSW indexes (with automatic NumPy cosine fallback for local SQLite development).
- **Transparent Hybrid Ranking (0–100)**: Combines configurable weights across Semantic Similarity (`50%`), Technical Skill Match (`25%`), Experience Compatibility (`10%`), Location/Work Mode (`10%`), and Employment Type (`5%`), displaying human-readable reasons for every match.
- **Skill & Intent Extraction**: Automatically extracts canonical skills (with alias normalization) and infers location, seniority, remote/hybrid mode, and job type from plain-English queries.
- **Personalized Recommendations**: Synthesizes candidate profile skills, preferences, saved jobs, and search history into tailored recommendations.
- **Full Candidate Workspace**: JWT authentication, profile & skill inventory editor, bookmarking, application stage tracking, search history, and interactive Recharts analytics with light/dark theme support.

---

## Architecture Diagram

```
┌───────────────────────────┐        HTTP / REST + JWT        ┌────────────────────────────────────┐
│  React + Vite + TS        │ ──────────────────────────────▶ │  FastAPI Backend (Python 3.11+)    │
│  Tailwind + Recharts      │                                 │  • Auth & Candidate Profile APIs   │
│  • Smart Search & Sliders │ ◀────────────────────────────── │  • SentenceTransformers MiniLM-L6  │
│  • Match Breakdown UI     │        JSON Ranked Results      │  • Skill & Intent Extractor        │
└───────────────────────────┘                                 │  • Hybrid Ranking Engine (0–100)   │
                                                              └─────────────────┬──────────────────┘
                                                                                │ SQLAlchemy + Alembic
                                                                                ▼
                                                              ┌────────────────────────────────────┐
                                                              │  PostgreSQL 16 + pgvector          │
                                                              │  • Relational tables (8 tables)    │
                                                              │  • job_embeddings vector(384) HNSW │
                                                              └────────────────────────────────────┘
```

---

## Technology Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons, React Router, Axios, Recharts
- **Backend**: Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, JWT (`python-jose`), `passlib[bcrypt]`, SlowAPI rate limiting
- **AI / NLP**: `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dim), NumPy, custom skill taxonomy & intent parser
- **Database**: PostgreSQL 16 + `pgvector` (`HNSW` cosine index)
- **Testing & DevOps**: Pytest, Docker & Docker Compose, Swagger/OpenAPI (`/docs`)

---

## Project Structure

```
SmartSearch-AI/
├── backend/
│   ├── app/
│   │   ├── api/routes/         # Auth, candidates, jobs, search, recommendations, saved, applications, analytics
│   │   ├── core/               # Config, JWT security, rate limiting, exception handlers
│   │   ├── database/           # Base, session, demo seed data
│   │   ├── models/             # SQLAlchemy models + pgvector EmbeddingVector type
│   │   ├── schemas/            # Pydantic request/response models
│   │   ├── services/           # Embedding, semantic search, hybrid ranking, skill extraction, recommendations
│   │   └── main.py             # FastAPI entrypoint
│   ├── alembic/                # Database migrations
│   ├── tests/                  # Unit, database, auth, semantic search & API integration tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable UI primitives, JobCard, MatchBreakdown, ThemeToggle
│   │   ├── context/            # AuthContext, ThemeContext
│   │   ├── layouts/            # AppLayout with responsive navigation
│   │   ├── pages/              # Landing, Login, Register, Dashboard, SmartSearch, JobDetails, Profile, Saved, Applications, Analytics
│   │   ├── services/           # Axios API layer
│   │   └── types/              # TypeScript interfaces
│   ├── Dockerfile
│   └── package.json
├── database/
│   ├── init.sql                # PostgreSQL + pgvector schema & HNSW index
│   └── seed.sql                # Sample SQL seed data
├── docs/
│   ├── ARCHITECTURE.md
│   └── API_GUIDE.md
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## Installation & Setup

### Option 1: Docker Compose (Recommended — Full PostgreSQL + pgvector Stack)

```bash
docker compose up --build
```

- Frontend: `http://localhost:5173`
- Backend API & Swagger Docs: `http://localhost:8000/docs`
- PostgreSQL + pgvector: `localhost:5432`

### Option 2: Local Development (Backend + Frontend)

#### 1. Configure Environment Variables
```bash
cp backend/.env.example backend/.env
```
Edit `backend/.env` and set `SECRET_KEY` and `DATABASE_URL` (use PostgreSQL + pgvector in production, or keep the default SQLite URL for instant local development without a local Postgres server).

#### 2. Database Setup (PostgreSQL + pgvector)
```bash
psql -U postgres -d smartsearch_db -f database/init.sql
cd backend
alembic upgrade head
```

#### 3. Run the Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
On startup, the backend initializes tables and idempotently seeds **24 realistic demo jobs** (with real `all-MiniLM-L6-v2` embeddings) and a **demo candidate account**:
- **Email**: `demo@smartsearch.ai`
- **Password**: `DemoPass123!`

#### 4. Run the Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Running Tests

```bash
cd backend
pytest -v
```
Includes unit tests for 384-dim embedding generation, cosine similarity, hybrid ranking weights, all 4 natural language search scenarios, authentication, database schema integrity, and full REST API integration tests.

---

## API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- Detailed endpoint reference: [docs/API_GUIDE.md](docs/API_GUIDE.md)

---

## Screenshots

Add application screenshots to `docs/screenshots/` after running locally:
- Landing Page & Natural Language Hero Search
- Smart Search Page with Match Breakdown & Configurable Ranking Sliders
- Candidate Dashboard & Personalized Recommendations
- Analytics Dashboard (Recharts Skill Demand & Pipeline Charts)

---

## Future Improvements

- Scheduled external job board connectors (Greenhouse, Lever, RSS) via `JobIngestionService`
- Cross-encoder reranking (`ms-marco-MiniLM`) as an optional second-stage precision reranker
- Resume PDF parsing to auto-populate candidate skills and experience
- Email alerts for newly ingested high-match roles
