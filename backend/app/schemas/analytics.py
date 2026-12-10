from typing import List
from pydantic import BaseModel

from app.schemas.search import SearchHistoryItem


class SkillStat(BaseModel):
    skill: str
    count: int


class StatusStat(BaseModel):
    status: str
    count: int


class SearchTrendPoint(BaseModel):
    date: str
    searches: int


class AnalyticsDashboardResponse(BaseModel):
    total_jobs: int
    total_searches: int
    saved_jobs_count: int
    applications_count: int
    profile_completion: int
    recent_searches: List[SearchHistoryItem]
    top_matched_skills: List[SkillStat]
    market_skill_demand: List[SkillStat]
    application_status_breakdown: List[StatusStat]
    search_activity_trend: List[SearchTrendPoint]
