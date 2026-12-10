from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class JobBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    company: str = Field(..., min_length=2, max_length=150)
    description: str = Field(..., min_length=20)
    required_skills: List[str] = Field(default_factory=list)
    experience_level: str = Field(default="Mid", max_length=50)
    min_years_experience: float = Field(default=0.0, ge=0.0, le=50.0)
    max_years_experience: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    location: str = Field(..., min_length=2, max_length=150)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    salary_currency: str = Field(default="USD", max_length=10)
    employment_type: str = Field(default="Full-time", max_length=50)
    work_mode: str = Field(default="Remote", max_length=50)
    application_url: str = Field(default="https://example.com/demo-apply", max_length=500)


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    company: Optional[str] = Field(default=None, min_length=2, max_length=150)
    description: Optional[str] = Field(default=None, min_length=20)
    required_skills: Optional[List[str]] = None
    experience_level: Optional[str] = None
    min_years_experience: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    max_years_experience: Optional[float] = Field(default=None, ge=0.0, le=50.0)
    location: Optional[str] = None
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    salary_currency: Optional[str] = None
    employment_type: Optional[str] = None
    work_mode: Optional[str] = None
    application_url: Optional[str] = None


class MatchBreakdownSchema(BaseModel):
    overall_score: float
    semantic_score: float
    skill_score: float
    experience_score: float
    location_score: float
    employment_type_score: float
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    reasons: List[str] = []
    weights_used: Dict[str, float] = {}


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    description: str
    required_skills: List[str]
    experience_level: str
    min_years_experience: float
    max_years_experience: Optional[float]
    location: str
    salary_min: Optional[int]
    salary_max: Optional[int]
    salary_currency: str
    employment_type: str
    work_mode: str
    application_url: str
    posted_date: datetime
    is_demo: bool
    source: str
    is_saved: bool = False
    application_status: Optional[str] = None
    match_breakdown: Optional[MatchBreakdownSchema] = None

    model_config = {"from_attributes": True}


class PaginatedJobsResponse(BaseModel):
    items: List[JobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
