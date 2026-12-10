from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.models.candidate import CandidateProfile
from app.models.saved_job import SavedJob
from app.models.search_history import SearchHistory
from app.services.semantic_search import SearchResultItem, SemanticSearchService
from app.services.skill_extractor import QueryIntent, normalize_skill_list


class RecommendationService:
    """Generates personalized job recommendations from candidate profile, saved jobs, and search history."""

    def __init__(self, search_service: Optional[SemanticSearchService] = None) -> None:
        self.search_service = search_service or SemanticSearchService()

    def get_recommendations(
        self,
        db: Session,
        user_id: int,
        limit: int = 8,
    ) -> List[SearchResultItem]:
        profile = (
            db.query(CandidateProfile)
            .options(joinedload(CandidateProfile.skills))
            .filter(CandidateProfile.user_id == user_id)
            .first()
        )
        saved = (
            db.query(SavedJob)
            .options(joinedload(SavedJob.job))
            .filter(SavedJob.user_id == user_id)
            .order_by(SavedJob.created_at.desc())
            .limit(5)
            .all()
        )
        recent_searches = (
            db.query(SearchHistory)
            .filter(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.created_at.desc())
            .limit(5)
            .all()
        )

        # Build a rich personalized semantic query from profile + saved jobs + search history
        parts: List[str] = []
        skill_names: List[str] = []

        if profile:
            if profile.preferred_roles:
                parts.append(f"Preferred roles: {', '.join(profile.preferred_roles)}.")
            if profile.headline:
                parts.append(f"Profile: {profile.headline}.")
            if profile.skills:
                skill_names.extend([s.skill_name for s in profile.skills])
                parts.append(f"Skills: {', '.join(s.skill_name for s in profile.skills)}.")
            if profile.experience_level:
                parts.append(f"Experience level: {profile.experience_level}.")
            if profile.preferred_locations:
                parts.append(f"Preferred locations: {', '.join(profile.preferred_locations)}.")
            if profile.work_mode_preference and profile.work_mode_preference != "Any":
                parts.append(f"Work mode: {profile.work_mode_preference}.")

        for s_job in saved:
            if s_job.job:
                parts.append(f"Interested in role like {s_job.job.title}.")
                skill_names.extend(s_job.job.required_skills or [])

        for search in recent_searches:
            parts.append(search.query)

        if not parts:
            parts.append("Software Engineer Python Machine Learning Full-Stack React FastAPI")

        personalized_query = " ".join(parts)
        results, _ = self.search_service.search_hybrid(
            db=db,
            query_text=personalized_query,
            user_id=user_id,
            candidate=profile,
            limit=limit + len(saved),
            log_history=False,
        )

        # Prioritize roles not already saved, or boost matching skills from saved/history
        saved_ids = {s.job_id for s in saved}
        filtered = [item for item in results if item.job.id not in saved_ids]
        if len(filtered) < limit:
            filtered = results

        # Enrich intent skills for transparency
        _ = QueryIntent(skills=normalize_skill_list(skill_names))
        return filtered[:limit]
