from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.schemas.job import JobResponse


class SaveJobRequest(BaseModel):
    notes: Optional[str] = Field(default=None, max_length=1000)


class SavedJobResponse(BaseModel):
    id: int
    job_id: int
    notes: Optional[str]
    created_at: datetime
    job: JobResponse
