import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.api.deps import (
    get_current_user,
    get_current_user_optional,
    get_user_candidate_profile,
    get_user_job_flags,
    serialize_job,
)
from app.database.session import get_db
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse, JobUpdate, PaginatedJobsResponse
from app.services.embedding_service import get_embedding_service
from app.services.job_ingestion import JobIngestionService
from app.services.ranking_service import HybridRankingService
from app.services.skill_extractor import normalize_skill_list

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("", response_model=PaginatedJobsResponse)
def list_jobs(
    q: Optional[str] = Query(default=None, description="Keyword filter across title, company, description"),
    location: Optional[str] = Query(default=None),
    work_mode: Optional[str] = Query(default=None),
    employment_type: Optional[str] = Query(default=None),
    experience_level: Optional[str] = Query(default=None),
    skill: Optional[str] = Query(default=None),
    sort_by: str = Query(default="posted_date", pattern="^(posted_date|salary_max|title)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> PaginatedJobsResponse:
    stmt = db.query(Job)

    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.filter(
            or_(Job.title.ilike(pattern), Job.company.ilike(pattern), Job.description.ilike(pattern))
        )
    if location:
        stmt = stmt.filter(Job.location.ilike(f"%{location.strip()}%"))
    if work_mode and work_mode.lower() != "all":
        stmt = stmt.filter(Job.work_mode.ilike(work_mode.strip()))
    if employment_type and employment_type.lower() != "all":
        stmt = stmt.filter(Job.employment_type.ilike(employment_type.strip()))
    if experience_level and experience_level.lower() != "all":
        stmt = stmt.filter(Job.experience_level.ilike(experience_level.strip()))

    all_matching = stmt.all()

    if skill:
        skill_lower = skill.strip().lower()
        all_matching = [
            j for j in all_matching if any(skill_lower in s.lower() for s in (j.required_skills or []))
        ]

    reverse = sort_order == "desc"
    if sort_by == "salary_max":
        all_matching.sort(key=lambda j: j.salary_max or 0, reverse=reverse)
    elif sort_by == "title":
        all_matching.sort(key=lambda j: j.title.lower(), reverse=reverse)
    else:
        all_matching.sort(key=lambda j: j.posted_date, reverse=reverse)

    total = len(all_matching)
    total_pages = max(1, math.ceil(total / page_size))
    start = (page - 1) * page_size
    page_items = all_matching[start : start + page_size]

    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return PaginatedJobsResponse(
        items=[serialize_job(job, saved_ids=saved_ids, app_statuses=app_statuses) for job in page_items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> JobResponse:
    job = db.query(Job).options(joinedload(Job.embedding_record)).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    breakdown = None
    candidate = get_user_candidate_profile(db, current_user)
    if candidate and job.embedding_record:
        emb_svc = get_embedding_service()
        profile_text = " ".join(
            [
                candidate.headline or "",
                " ".join(candidate.preferred_roles or []),
                " ".join(s.skill_name for s in (candidate.skills or [])),
            ]
        ).strip()
        if profile_text:
            profile_vec = emb_svc.encode_text(profile_text)
            cos_sim = emb_svc.cosine_similarity(profile_vec, job.embedding_record.embedding)
        else:
            cos_sim = 0.5
        breakdown = HybridRankingService().score_job(
            job=job,
            cosine_sim=cos_sim,
            candidate=candidate,
        )

    return serialize_job(job, saved_ids=saved_ids, app_statuses=app_statuses, breakdown=breakdown)


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobResponse:
    job = Job(
        title=payload.title.strip(),
        company=payload.company.strip(),
        description=payload.description.strip(),
        required_skills=normalize_skill_list(payload.required_skills),
        experience_level=payload.experience_level,
        min_years_experience=payload.min_years_experience,
        max_years_experience=payload.max_years_experience,
        location=payload.location.strip(),
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
        salary_currency=payload.salary_currency,
        employment_type=payload.employment_type,
        work_mode=payload.work_mode,
        application_url=payload.application_url,
        is_demo=False,
        source="User Created",
    )
    db.add(job)
    db.flush()
    JobIngestionService().create_or_update_job_embedding(db, job)
    db.commit()
    db.refresh(job)
    return serialize_job(job)


@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    payload: JobUpdate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobResponse:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "required_skills" in update_data and update_data["required_skills"] is not None:
        update_data["required_skills"] = normalize_skill_list(update_data["required_skills"])

    for key, value in update_data.items():
        setattr(job, key, value)

    JobIngestionService().create_or_update_job_embedding(db, job)
    db.commit()
    db.refresh(job)
    return serialize_job(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    db.delete(job)
    db.commit()
