from typing import List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_user_job_flags, serialize_job
from app.database.session import get_db
from app.models.application import Application
from app.models.job import Job
from app.models.user import User
from app.schemas.application import (
    ApplicationCreateRequest,
    ApplicationResponse,
    ApplicationUpdateRequest,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/{job_id}", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_to_job(
    job_id: int,
    payload: Optional[ApplicationCreateRequest] = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    existing = (
        db.query(Application)
        .filter(Application.user_id == current_user.id, Application.job_id == job_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied to this job.",
        )

    app_record = Application(
        user_id=current_user.id,
        job_id=job_id,
        status="applied",
        cover_note=payload.cover_note if payload else None,
    )
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return ApplicationResponse(
        id=app_record.id,
        job_id=app_record.job_id,
        status=app_record.status,
        cover_note=app_record.cover_note,
        applied_at=app_record.applied_at,
        updated_at=app_record.updated_at,
        job=serialize_job(job, saved_ids=saved_ids, app_statuses=app_statuses),
    )


@router.get("", response_model=List[ApplicationResponse])
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[ApplicationResponse]:
    rows = (
        db.query(Application)
        .options(joinedload(Application.job))
        .filter(Application.user_id == current_user.id)
        .order_by(Application.applied_at.desc())
        .all()
    )
    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return [
        ApplicationResponse(
            id=row.id,
            job_id=row.job_id,
            status=row.status,
            cover_note=row.cover_note,
            applied_at=row.applied_at,
            updated_at=row.updated_at,
            job=serialize_job(row.job, saved_ids=saved_ids, app_statuses=app_statuses),
        )
        for row in rows
        if row.job is not None
    ]


@router.put("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    payload: ApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    app_record = (
        db.query(Application)
        .options(joinedload(Application.job))
        .filter(Application.id == application_id, Application.user_id == current_user.id)
        .first()
    )
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found.")

    app_record.status = payload.status
    if payload.cover_note is not None:
        app_record.cover_note = payload.cover_note
    db.commit()
    db.refresh(app_record)

    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return ApplicationResponse(
        id=app_record.id,
        job_id=app_record.job_id,
        status=app_record.status,
        cover_note=app_record.cover_note,
        applied_at=app_record.applied_at,
        updated_at=app_record.updated_at,
        job=serialize_job(app_record.job, saved_ids=saved_ids, app_statuses=app_statuses),
    )
