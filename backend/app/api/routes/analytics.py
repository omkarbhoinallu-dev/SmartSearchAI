from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_user_candidate_profile
from app.api.routes.candidates import compute_profile_completion
from app.database.session import get_db
from app.models.application import Application
from app.models.job import Job
from app.models.saved_job import SavedJob
from app.models.search_history import SearchHistory
from app.models.user import User
from app.schemas.analytics import (
    AnalyticsDashboardResponse,
    SearchTrendPoint,
    SkillStat,
    StatusStat,
)
from app.schemas.search import SearchHistoryItem

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=AnalyticsDashboardResponse)
def get_dashboard_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalyticsDashboardResponse:
    total_jobs = db.query(Job).count()

    user_searches = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc())
        .all()
    )
    saved_jobs_count = db.query(SavedJob).filter(SavedJob.user_id == current_user.id).count()
    applications = db.query(Application).filter(Application.user_id == current_user.id).all()

    profile = get_user_candidate_profile(db, current_user)
    profile_completion = compute_profile_completion(current_user, profile) if profile else 10

    # Top matched skills across user searches (or candidate skills if no searches yet)
    matched_counter: Counter[str] = Counter()
    for search in user_searches:
        for skill in search.matched_skills or []:
            matched_counter[skill] += 1
    if not matched_counter and profile:
        for cs in profile.skills or []:
            matched_counter[cs.skill_name] += 1

    # Market skill demand across all jobs
    market_counter: Counter[str] = Counter()
    for (skills_list,) in db.query(Job.required_skills).all():
        for skill in skills_list or []:
            market_counter[skill] += 1

    # Application status distribution
    status_counter: Counter[str] = Counter()
    for app_row in applications:
        status_counter[app_row.status] += 1
    for default_status in ["applied", "interviewing", "offer", "rejected"]:
        status_counter.setdefault(default_status, 0)

    # Search activity trend by date (sorted ascending)
    date_counter: Counter[str] = Counter()
    for search in user_searches:
        day_str = search.created_at.strftime("%Y-%m-%d")
        date_counter[day_str] += 1
    trend = [
        SearchTrendPoint(date=day, searches=count)
        for day, count in sorted(date_counter.items())
    ]

    return AnalyticsDashboardResponse(
        total_jobs=total_jobs,
        total_searches=len(user_searches),
        saved_jobs_count=saved_jobs_count,
        applications_count=len(applications),
        profile_completion=profile_completion,
        recent_searches=[SearchHistoryItem.model_validate(s) for s in user_searches[:8]],
        top_matched_skills=[SkillStat(skill=k, count=v) for k, v in matched_counter.most_common(8)],
        market_skill_demand=[SkillStat(skill=k, count=v) for k, v in market_counter.most_common(10)],
        application_status_breakdown=[StatusStat(status=k, count=v) for k, v in status_counter.items()],
        search_activity_trend=trend,
    )
