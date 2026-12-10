from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.schemas.job import JobResponse, MatchBreakdownSchema


class RankingWeightsInput(BaseModel):
    semantic: float = Field(default=0.50, ge=0.0, le=1.0)
    skill: float = Field(default=0.25, ge=0.0, le=1.0)
    experience: float = Field(default=0.10, ge=0.0, le=1.0)
    location: float = Field(default=0.10, ge=0.0, le=1.0)
    employment_type: float = Field(default=0.05, ge=0.0, le=1.0)


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    location: Optional[str] = None
    work_mode: Optional[str] = None
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    min_salary: Optional[int] = Field(default=None, ge=0)
    limit: int = Field(default=20, ge=1, le=50)
    weights: Optional[RankingWeightsInput] = None


class RankedJobResult(BaseModel):
    job: JobResponse
    match_breakdown: MatchBreakdownSchema


class QueryIntentSummary(BaseModel):
    extracted_skills: List[str] = []
    inferred_experience_level: Optional[str] = None
    inferred_work_mode: Optional[str] = None
    inferred_employment_type: Optional[str] = None
    inferred_location: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    search_mode: str
    total_results: int
    intent: QueryIntentSummary
    results: List[RankedJobResult]


class SearchHistoryItem(BaseModel):
    id: int
    query: str
    search_mode: str
    filters: Dict[str, Any]
    results_count: int
    matched_skills: List[str]
    created_at: datetime

    model_config = {"from_attributes": True}
