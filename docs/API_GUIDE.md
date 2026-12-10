# SmartSearch AI REST API Guide

Interactive Swagger/OpenAPI documentation is available at `/docs` and ReDoc at `/redoc` when the backend server is running.

## Endpoints Summary

### Authentication
- `POST /api/auth/register` — Register a new candidate account and initialize profile.
- `POST /api/auth/login` — Authenticate and receive a JWT Bearer token.
- `POST /api/auth/logout` — Stateless logout confirmation.
- `GET /api/auth/me` — Retrieve authenticated user metadata.

### Candidate Profile
- `GET /api/candidates/profile` — Retrieve full candidate profile, skills, and completion percentage.
- `PUT /api/candidates/profile` — Update profile fields, preferences, and skill inventory.

### Jobs
- `GET /api/jobs` — List jobs with keyword, location, work_mode, employment_type, experience_level, skill filters, sorting, and pagination.
- `GET /api/jobs/{job_id}` — Fetch job details plus personalized match breakdown (if authenticated).
- `POST /api/jobs` — Create a job and automatically compute its 384-dim embedding.
- `PUT /api/jobs/{job_id}` — Update a job and refresh its embedding.
- `DELETE /api/jobs/{job_id}` — Delete a job.

### Semantic & Hybrid Search
- `POST /api/search/semantic` — Pure vector similarity search using `all-MiniLM-L6-v2` (rate-limited).
- `POST /api/search/hybrid` — Multi-signal hybrid ranking search with configurable weights (rate-limited).
- `GET /api/search/history` — Retrieve authenticated user's past search queries and extracted skills.

### Recommendations, Bookmarks, Applications & Analytics
- `GET /api/recommendations` — Personalized job recommendations.
- `POST /api/saved-jobs/{job_id}` / `GET /api/saved-jobs` / `DELETE /api/saved-jobs/{job_id}`
- `POST /api/applications/{job_id}` / `GET /api/applications` / `PUT /api/applications/{application_id}`
- `GET /api/analytics/dashboard` — Search stats, skill demand, matched skills, and application pipeline metrics.
