from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

from app.schemas.job import JobResponse

ApplicationStatusType = Literal["applied", "interviewing", "offer", "rejected", "withdrawn"]


class ApplicationCreateRequest(BaseModel):
    cover_note: Optional[str] = Field(default=None, max_length=2000)


class ApplicationUpdateRequest(BaseModel):
    status: ApplicationStatusType
    cover_note: Optional[str] = Field(default=None, max_length=2000)


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    status: str
    cover_note: Optional[str]
    applied_at: datetime
    updated_at: datetime
    job: JobResponse
