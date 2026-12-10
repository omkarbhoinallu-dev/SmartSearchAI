# SmartSearch AI Architecture

## Overview
SmartSearch AI implements a two-stage semantic + hybrid information retrieval pipeline:

1. **Vector Embedding & Storage**:
   - Job descriptions, titles, required skills, and metadata are encoded into 384-dimensional L2-normalized vectors using `sentence-transformers/all-MiniLM-L6-v2`.
   - Vectors are stored in `job_embeddings` using `pgvector`'s `vector(384)` column with an HNSW cosine similarity index (`vector_cosine_ops`) on PostgreSQL (and JSON-backed cosine similarity for local SQLite development).

2. **Query Intent & Skill Extraction**:
   - Natural language queries are parsed by `app/services/skill_extractor.py` to detect canonical technical skills (with alias normalization such as `ml` -> `Machine Learning`, `postgres` -> `PostgreSQL`), experience level (`fresh graduates` -> `Entry`), work mode (`remote`), employment type (`internship`), and known cities (`Pune`).

3. **Hybrid Ranking Algorithm (`0–100`)**:
   - Semantic similarity: **50%** (cosine similarity between query embedding and job embedding)
   - Technical skill match: **25%** (overlap across extracted query skills and candidate profile skills)
   - Experience match: **10%** (level & years compatibility)
   - Location & work mode preference: **10%**
   - Employment type preference: **5%**
   - Weights are configurable via environment variables or per-query in `/api/search/hybrid`.

4. **Personalized Recommendations**:
   - `RecommendationService` synthesizes a candidate's profile skills, preferred roles, preferred locations, bookmarked jobs, and recent search history into a composite semantic query and runs hybrid ranking against unvisited opportunities.
