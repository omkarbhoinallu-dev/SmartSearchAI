from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.models.candidate import CandidateProfile
from app.models.job import Job, JobEmbedding
from app.models.search_history import SearchHistory
from app.services.embedding_service import EmbeddingService, get_embedding_service
from app.services.ranking_service import HybridRankingService, MatchBreakdown, RankingWeights
from app.services.skill_extractor import QueryIntent, extract_query_intent


@dataclass
class SearchResultItem:
    job: Job
    breakdown: MatchBreakdown


class SemanticSearchService:
    """Performs vector similarity retrieval (pgvector on Postgres, cosine fallback on SQLite) + hybrid ranking."""

    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        ranking_service: Optional[HybridRankingService] = None,
    ) -> None:
        self.embedding_service = embedding_service or get_embedding_service()
        self.ranking_service = ranking_service or HybridRankingService()
        self.settings = get_settings()

    def _apply_filters(
        self,
        query_obj: Any,
        location: Optional[str] = None,
        work_mode: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        min_salary: Optional[int] = None,
    ) -> Any:
        if location:
            query_obj = query_obj.filter(Job.location.ilike(f"%{location.strip()}%"))
        if work_mode and work_mode.lower() != "all":
            query_obj = query_obj.filter(Job.work_mode.ilike(work_mode.strip()))
        if employment_type and employment_type.lower() != "all":
            query_obj = query_obj.filter(Job.employment_type.ilike(employment_type.strip()))
        if experience_level and experience_level.lower() != "all":
            query_obj = query_obj.filter(Job.experience_level.ilike(experience_level.strip()))
        if min_salary is not None:
            query_obj = query_obj.filter((Job.salary_max >= min_salary) | (Job.salary_min >= min_salary))
        return query_obj

    def _retrieve_candidates_with_similarity(
        self,
        db: Session,
        query_vector: List[float],
        location: Optional[str] = None,
        work_mode: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        min_salary: Optional[int] = None,
        candidate_pool_size: int = 100,
    ) -> List[Tuple[Job, float]]:
        dialect_name = db.bind.dialect.name if db.bind is not None else "sqlite"

        if dialect_name == "postgresql":
            distance_expr = JobEmbedding.embedding.cosine_distance(query_vector).label("distance")
            stmt = (
                db.query(Job, distance_expr)
                .join(JobEmbedding, Job.id == JobEmbedding.job_id)
            )
            stmt = self._apply_filters(
                stmt,
                location=location,
                work_mode=work_mode,
                employment_type=employment_type,
                experience_level=experience_level,
                min_salary=min_salary,
            )
            rows = stmt.order_by(distance_expr.asc()).limit(candidate_pool_size).all()
            return [(job, max(0.0, 1.0 - float(dist))) for job, dist in rows]

        # SQLite / generic dialect fallback using exact cosine similarity in NumPy
        stmt = db.query(Job).options(joinedload(Job.embedding_record)).join(JobEmbedding)
        stmt = self._apply_filters(
            stmt,
            location=location,
            work_mode=work_mode,
            employment_type=employment_type,
            experience_level=experience_level,
            min_salary=min_salary,
        )
        jobs = stmt.all()
        scored: List[Tuple[Job, float]] = []
        for job in jobs:
            if not job.embedding_record:
                continue
            sim = self.embedding_service.cosine_similarity(query_vector, job.embedding_record.embedding)
            scored.append((job, sim))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:candidate_pool_size]

    def search_semantic(
        self,
        db: Session,
        query_text: str,
        user_id: Optional[int] = None,
        candidate: Optional[CandidateProfile] = None,
        location: Optional[str] = None,
        work_mode: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        min_salary: Optional[int] = None,
        limit: int = 20,
        log_history: bool = True,
    ) -> Tuple[List[SearchResultItem], QueryIntent]:
        intent = extract_query_intent(query_text)
        query_vec = self.embedding_service.encode_text(query_text)
        pairs = self._retrieve_candidates_with_similarity(
            db=db,
            query_vector=query_vec,
            location=location,
            work_mode=work_mode,
            employment_type=employment_type,
            experience_level=experience_level,
            min_salary=min_salary,
        )

        semantic_only_weights = RankingWeights(
            semantic=1.0, skill=0.0, experience=0.0, location=0.0, employment_type=0.0
        )
        results: List[SearchResultItem] = []
        for job, sim in pairs[:limit]:
            breakdown = self.ranking_service.score_job(
                job=job,
                cosine_sim=sim,
                intent=intent,
                candidate=candidate,
                explicit_location=location,
                explicit_work_mode=work_mode,
                explicit_employment_type=employment_type,
                explicit_experience_level=experience_level,
                weights=semantic_only_weights,
            )
            results.append(SearchResultItem(job=job, breakdown=breakdown))

        if log_history:
            self._record_history(
                db=db,
                user_id=user_id,
                query=query_text,
                mode="semantic",
                filters={
                    "location": location,
                    "work_mode": work_mode,
                    "employment_type": employment_type,
                    "experience_level": experience_level,
                    "min_salary": min_salary,
                },
                results=results,
                intent=intent,
            )
        return results, intent

    def search_hybrid(
        self,
        db: Session,
        query_text: str,
        user_id: Optional[int] = None,
        candidate: Optional[CandidateProfile] = None,
        location: Optional[str] = None,
        work_mode: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        min_salary: Optional[int] = None,
        weights: Optional[RankingWeights] = None,
        limit: int = 20,
        log_history: bool = True,
    ) -> Tuple[List[SearchResultItem], QueryIntent]:
        intent = extract_query_intent(query_text)
        query_vec = self.embedding_service.encode_text(query_text)
        pairs = self._retrieve_candidates_with_similarity(
            db=db,
            query_vector=query_vec,
            location=location,
            work_mode=work_mode,
            employment_type=employment_type,
            experience_level=experience_level,
            min_salary=min_salary,
        )

        results: List[SearchResultItem] = []
        for job, sim in pairs:
            breakdown = self.ranking_service.score_job(
                job=job,
                cosine_sim=sim,
                intent=intent,
                candidate=candidate,
                explicit_location=location,
                explicit_work_mode=work_mode,
                explicit_employment_type=employment_type,
                explicit_experience_level=experience_level,
                weights=weights,
            )
            results.append(SearchResultItem(job=job, breakdown=breakdown))

        results.sort(key=lambda item: item.breakdown.overall_score, reverse=True)
        top_results = results[:limit]

        if log_history:
            self._record_history(
                db=db,
                user_id=user_id,
                query=query_text,
                mode="hybrid",
                filters={
                    "location": location,
                    "work_mode": work_mode,
                    "employment_type": employment_type,
                    "experience_level": experience_level,
                    "min_salary": min_salary,
                },
                results=top_results,
                intent=intent,
            )
        return top_results, intent

    @staticmethod
    def _record_history(
        db: Session,
        user_id: Optional[int],
        query: str,
        mode: str,
        filters: Dict[str, Any],
        results: List[SearchResultItem],
        intent: QueryIntent,
    ) -> None:
        cleaned_filters = {k: v for k, v in filters.items() if v is not None and v != ""}
        matched_skills_set: List[str] = list(dict.fromkeys(intent.skills))
        for item in results[:5]:
            for sk in item.breakdown.matched_skills:
                if sk not in matched_skills_set:
                    matched_skills_set.append(sk)

        entry = SearchHistory(
            user_id=user_id,
            query=query,
            search_mode=mode,
            filters=cleaned_filters,
            results_count=len(results),
            top_job_ids=[item.job.id for item in results[:5]],
            matched_skills=matched_skills_set[:10],
        )
        db.add(entry)
        db.commit()
