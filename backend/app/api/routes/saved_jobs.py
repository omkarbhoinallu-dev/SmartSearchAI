from typing import List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_user_job_flags, serialize_job
from app.database.session import get_db
from app.models.job import Job
from app.models.saved_job import SavedJob
from app.models.user import User
from app.schemas.saved_job import SaveJobRequest, SavedJobResponse

router = APIRouter(prefix="/saved-jobs", tags=["Saved Jobs"])


@router.post("/{job_id}", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
def save_job(
    job_id: int,
    payload: Optional[SaveJobRequest] = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedJobResponse:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if existing:
        if payload and payload.notes is not None:
            existing.notes = payload.notes
            db.commit()
            db.refresh(existing)
        saved_ids, app_statuses = get_user_job_flags(db, current_user)
        return SavedJobResponse(
            id=existing.id,
            job_id=existing.job_id,
            notes=existing.notes,
            created_at=existing.created_at,
            job=serialize_job(job, saved_ids=saved_ids, app_statuses=app_statuses),
        )

    saved = SavedJob(
        user_id=current_user.id,
        job_id=job_id,
        notes=payload.notes if payload else None,
    )
    db.add(saved)
    db.commit()
    db.refresh(saved)

    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return SavedJobResponse(
        id=saved.id,
        job_id=saved.job_id,
        notes=saved.notes,
        created_at=saved.created_at,
        job=serialize_job(job, saved_ids=saved_ids, app_statuses=app_statuses),
    )


@router.get("", response_model=List[SavedJobResponse])
def list_saved_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[SavedJobResponse]:
    rows = (
        db.query(SavedJob)
        .options(joinedload(SavedJob.job))
        .filter(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.created_at.desc())
        .all()
    )
    saved_ids, app_statuses = get_user_job_flags(db, current_user)
    return [
        SavedJobResponse(
            id=row.id,
            job_id=row.job_id,
            notes=row.notes,
            created_at=row.created_at,
            job=serialize_job(row.job, saved_ids=saved_ids, app_statuses=app_statuses),
        )
        for row in rows
        if row.job is not None
    ]


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_saved_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    saved = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found.")
    db.delete(saved)
    db.commit()
