from datetime import datetime, timezone
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.job import Job, JobEmbedding
from app.services.embedding_service import EmbeddingService, get_embedding_service
from app.services.skill_extractor import normalize_skill_list


class JobIngestionService:
    """Extensible service to ingest, normalize, and embed job postings."""

    def __init__(self, embedding_service: EmbeddingService | None = None) -> None:
        self.embedding_service = embedding_service or get_embedding_service()

    def create_or_update_job_embedding(self, db: Session, job: Job) -> JobEmbedding:
        text = self.embedding_service.build_job_text(
            title=job.title,
            company=job.company,
            description=job.description,
            required_skills=job.required_skills or [],
            experience_level=job.experience_level,
            location=job.location,
            work_mode=job.work_mode,
            employment_type=job.employment_type,
        )
        vector = self.embedding_service.encode_text(text)

        existing = db.query(JobEmbedding).filter(JobEmbedding.job_id == job.id).first()
        if existing:
            existing.embedding = vector
            existing.model_name = self.embedding_service.model_name
            existing.dimension = self.embedding_service.dimension
            existing.updated_at = datetime.now(timezone.utc)
            db.add(existing)
            return existing

        record = JobEmbedding(
            job_id=job.id,
            model_name=self.embedding_service.model_name,
            dimension=self.embedding_service.dimension,
            embedding=vector,
        )
        db.add(record)
        return record

    def ingest_jobs(self, db: Session, jobs_payload: List[Dict[str, Any]], is_demo: bool = True, source: str = "Demo Seed") -> List[Job]:
        """Bulk ingest job dictionaries, generating embeddings in a single batch."""
        created_jobs: List[Job] = []
        texts_to_embed: List[str] = []

        for item in jobs_payload:
            skills = normalize_skill_list(item.get("required_skills", []))
            job = Job(
                title=item["title"],
                company=item["company"],
                description=item["description"],
                required_skills=skills,
                experience_level=item["experience_level"],
                min_years_experience=float(item.get("min_years_experience", 0.0)),
                max_years_experience=item.get("max_years_experience"),
                location=item["location"],
                salary_min=item.get("salary_min"),
                salary_max=item.get("salary_max"),
                salary_currency=item.get("salary_currency", "USD"),
                employment_type=item["employment_type"],
                work_mode=item["work_mode"],
                application_url=item.get("application_url", "https://example.com/demo-apply"),
                posted_date=item.get("posted_date", datetime.now(timezone.utc)),
                is_demo=is_demo,
                source=source,
            )
            db.add(job)
            db.flush()
            created_jobs.append(job)
            texts_to_embed.append(
                self.embedding_service.build_job_text(
                    title=job.title,
                    company=job.company,
                    description=job.description,
                    required_skills=job.required_skills,
                    experience_level=job.experience_level,
                    location=job.location,
                    work_mode=job.work_mode,
                    employment_type=job.employment_type,
                )
            )

        vectors = self.embedding_service.encode_batch(texts_to_embed)
        for job, vec in zip(created_jobs, vectors):
            emb = JobEmbedding(
                job_id=job.id,
                model_name=self.embedding_service.model_name,
                dimension=self.embedding_service.dimension,
                embedding=vec,
            )
            db.add(emb)

        db.commit()
        return created_jobs
