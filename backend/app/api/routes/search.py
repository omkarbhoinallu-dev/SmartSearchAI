from typing import List, Optional
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_user,
    get_current_user_optional,
    get_user_candidate_profile,
    get_user_job_flags,
    serialize_job,
)
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.database.session import get_db
from app.models.search_history import SearchHistory
from app.models.user import User
from app.schemas.job import MatchBreakdownSchema
from app.schemas.search import (
    QueryIntentSummary,
    RankedJobResult,
    SearchHistoryItem,
    SearchRequest,
    SearchResponse,
)
from app.services.ranking_service import RankingWeights
from app.services.semantic_search import SemanticSearchService

router = APIRouter(prefix="/search", tags=["Semantic Search"])
settings = get_settings()


def _format_results(
    items,
    saved_ids,
    app_statuses,
) -> List[RankedJobResult]:
    formatted: List[RankedJobResult] = []
    for item in items:
        mb = MatchBreakdownSchema(
            overall_score=item.breakdown.overall_score,
            semantic_score=item.breakdown.semantic_score,
            skill_score=item.breakdown.skill_score,
            experience_score=item.breakdown.experience_score,
            location_score=item.breakdown.location_score,
            employment_type_score=item.breakdown.employment_type_score,
            matched_skills=item.breakdown.matched_skills,
            missing_skills=item.breakdown.missing_skills,
            reasons=item.breakdown.reasons,
            weights_used=item.breakdown.weights_used,
        )
        job_resp = serialize_job(
            item.job,
            saved_ids=saved_ids,
            app_statuses=app_statuses,
            breakdown=item.breakdown,
        )
        formatted.append(RankedJobResult(job=job_resp, match_breakdown=mb))
    return formatted


@router.post("/semantic", response_model=SearchResponse)
@limiter.limit(settings.search_rate_limit)
def semantic_search(
    request: Request,
    payload: SearchRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> SearchResponse:
    candidate = get_user_candidate_profile(db, current_user)
    saved_ids, app_statuses = get_user_job_flags(db, current_user)

    service = SemanticSearchService()
    results, intent = service.search_semantic(
        db=db,
        query_text=payload.query,
        user_id=current_user.id if current_user else None,
        candidate=candidate,
        location=payload.location,
        work_mode=payload.work_mode,
        employment_type=payload.employment_type,
        experience_level=payload.experience_level,
        min_salary=payload.min_salary,
        limit=payload.limit,
        log_history=True,
    )

    return SearchResponse(
        query=payload.query,
        search_mode="semantic",
        total_results=len(results),
        intent=QueryIntentSummary(
            extracted_skills=intent.skills,
            inferred_experience_level=intent.experience_level,
            inferred_work_mode=intent.work_mode,
            inferred_employment_type=intent.employment_type,
            inferred_location=intent.location,
        ),
        results=_format_results(results, saved_ids, app_statuses),
    )


@router.post("/hybrid", response_model=SearchResponse)
@limiter.limit(settings.search_rate_limit)
def hybrid_search(
    request: Request,
    payload: SearchRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> SearchResponse:
    candidate = get_user_candidate_profile(db, current_user)
    saved_ids, app_statuses = get_user_job_flags(db, current_user)

    weights = None
    if payload.weights:
        weights = RankingWeights(
            semantic=payload.weights.semantic,
            skill=payload.weights.skill,
            experience=payload.weights.experience,
            location=payload.weights.location,
            employment_type=payload.weights.employment_type,
        )

    service = SemanticSearchService()
    results, intent = service.search_hybrid(
        db=db,
        query_text=payload.query,
        user_id=current_user.id if current_user else None,
        candidate=candidate,
        location=payload.location,
        work_mode=payload.work_mode,
        employment_type=payload.employment_type,
        experience_level=payload.experience_level,
        min_salary=payload.min_salary,
        weights=weights,
        limit=payload.limit,
        log_history=True,
    )

    return SearchResponse(
        query=payload.query,
        search_mode="hybrid",
        total_results=len(results),
        intent=QueryIntentSummary(
            extracted_skills=intent.skills,
            inferred_experience_level=intent.experience_level,
            inferred_work_mode=intent.work_mode,
            inferred_employment_type=intent.employment_type,
            inferred_location=intent.location,
        ),
        results=_format_results(results, saved_ids, app_statuses),
    )


@router.get("/history", response_model=List[SearchHistoryItem])
def get_search_history(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[SearchHistoryItem]:
    rows = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc())
        .limit(min(limit, 50))
        .all()
    )
    return [SearchHistoryItem.model_validate(row) for row in rows]
