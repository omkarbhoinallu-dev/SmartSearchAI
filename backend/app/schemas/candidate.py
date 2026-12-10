from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CandidateSkillItem(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=100)
    proficiency: str = Field(default="Intermediate", max_length=50)
    years: float = Field(default=1.0, ge=0.0, le=50.0)

    model_config = {"from_attributes": True}


class CandidateProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    headline: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = Field(default=None, max_length=2000)
    experience_level: Optional[str] = Field(default=None, max_length=50)
    years_of_experience: Optional[float] = Field(default=None, ge=0.0, le=60.0)
    education: Optional[str] = Field(default=None, max_length=255)
    preferred_roles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    expected_salary_min: Optional[int] = Field(default=None, ge=0)
    expected_salary_max: Optional[int] = Field(default=None, ge=0)
    salary_currency: Optional[str] = Field(default=None, max_length=10)
    employment_type_preference: Optional[str] = Field(default=None, max_length=50)
    work_mode_preference: Optional[str] = Field(default=None, max_length=50)
    skills: Optional[List[CandidateSkillItem]] = None


class CandidateProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    headline: Optional[str] = None
    bio: Optional[str] = None
    experience_level: str
    years_of_experience: float
    education: Optional[str] = None
    preferred_roles: List[str] = []
    preferred_locations: List[str] = []
    expected_salary_min: Optional[int] = None
    expected_salary_max: Optional[int] = None
    salary_currency: str
    employment_type_preference: str
    work_mode_preference: str
    skills: List[CandidateSkillItem] = []
    profile_completion: int = 0
    updated_at: datetime
