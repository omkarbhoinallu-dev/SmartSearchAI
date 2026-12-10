from typing import Optional, Set, Dict
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, joinedload

from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.job import Job
from app.models.saved_job import SavedJob
from app.models.user import User
from app.schemas.job import JobResponse, MatchBreakdownSchema
from app.services.ranking_service import MatchBreakdown

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials or not credentials.credentials:
        return None
    payload = decode_access_token(credentials.credentials)
    if not payload:
        return None
    try:
        user_id = int(payload["sub"])
    except (ValueError, KeyError):
        return None
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    return user


def get_current_user(
    user: Optional[User] = Depends(get_current_user_optional),
) -> User:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials are missing or invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_user_candidate_profile(db: Session, user: Optional[User]) -> Optional[CandidateProfile]:
    if not user:
        return None
    return (
        db.query(CandidateProfile)
        .options(joinedload(CandidateProfile.skills))
        .filter(CandidateProfile.user_id == user.id)
        .first()
    )


def get_user_job_flags(db: Session, user: Optional[User]) -> tuple[Set[int], Dict[int, str]]:
    if not user:
        return set(), {}
    saved_ids = {
        row.job_id for row in db.query(SavedJob.job_id).filter(SavedJob.user_id == user.id).all()
    }
    app_statuses = {
        row.job_id: row.status
        for row in db.query(Application.job_id, Application.status)
        .filter(Application.user_id == user.id)
        .all()
    }
    return saved_ids, app_statuses


def serialize_job(
    job: Job,
    saved_ids: Optional[Set[int]] = None,
    app_statuses: Optional[Dict[int, str]] = None,
    breakdown: Optional[MatchBreakdown] = None,
) -> JobResponse:
    mb_schema = (
        MatchBreakdownSchema(
            overall_score=breakdown.overall_score,
            semantic_score=breakdown.semantic_score,
            skill_score=breakdown.skill_score,
            experience_score=breakdown.experience_score,
            location_score=breakdown.location_score,
            employment_type_score=breakdown.employment_type_score,
            matched_skills=breakdown.matched_skills,
            missing_skills=breakdown.missing_skills,
            reasons=breakdown.reasons,
            weights_used=breakdown.weights_used,
        )
        if breakdown
        else None
    )
    return JobResponse(
        id=job.id,
        title=job.title,
        company=job.company,
        description=job.description,
        required_skills=job.required_skills or [],
        experience_level=job.experience_level,
        min_years_experience=job.min_years_experience,
        max_years_experience=job.max_years_experience,
        location=job.location,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        employment_type=job.employment_type,
        work_mode=job.work_mode,
        application_url=job.application_url,
        posted_date=job.posted_date,
        is_demo=job.is_demo,
        source=job.source,
        is_saved=(job.id in saved_ids) if saved_ids else False,
        application_status=(app_statuses or {}).get(job.id),
        match_breakdown=mb_schema,
    )
