from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_user_candidate_profile, get_user_job_flags, serialize_job
from app.database.session import get_db
from app.models.user import User
from app.schemas.job import MatchBreakdownSchema
from app.schemas.recommendation import RecommendationsResponse
from app.schemas.search import RankedJobResult
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("", response_model=RecommendationsResponse)
def get_recommendations(
    limit: int = Query(default=6, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecommendationsResponse:
    profile = get_user_candidate_profile(db, current_user)
    saved_ids, app_statuses = get_user_job_flags(db, current_user)

    items = RecommendationService().get_recommendations(db=db, user_id=current_user.id, limit=limit)

    based_on: List[str] = []
    if profile and profile.skills:
        based_on.append("Candidate Skills")
    if profile and profile.preferred_roles:
        based_on.append("Preferred Roles")
    if profile and profile.preferred_locations:
        based_on.append("Preferred Locations")
    if saved_ids:
        based_on.append("Saved Jobs")
    based_on.append("Search History")

    recs: List[RankedJobResult] = []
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
        recs.append(
            RankedJobResult(
                job=serialize_job(item.job, saved_ids=saved_ids, app_statuses=app_statuses, breakdown=item.breakdown),
                match_breakdown=mb,
            )
        )

    return RecommendationsResponse(
        total=len(recs),
        based_on=based_on,
        recommendations=recs,
    )
