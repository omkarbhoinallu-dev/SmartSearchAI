from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.candidate import CandidateProfile, CandidateSkill
from app.models.user import User
from app.schemas.candidate import (
    CandidateProfileResponse,
    CandidateProfileUpdate,
    CandidateSkillItem,
)
from app.services.skill_extractor import normalize_skill

router = APIRouter(prefix="/candidates", tags=["Candidate Profile"])


def compute_profile_completion(user: User, profile: CandidateProfile) -> int:
    checks = [
        bool(user.full_name),
        bool(profile.headline),
        bool(profile.bio),
        bool(profile.education),
        bool(profile.experience_level),
        profile.years_of_experience is not None,
        len(profile.preferred_roles or []) > 0,
        len(profile.preferred_locations or []) > 0,
        len(profile.skills or []) > 0,
        bool(profile.work_mode_preference),
    ]
    return int(round((sum(checks) / len(checks)) * 100))


def _serialize_profile(user: User, profile: CandidateProfile) -> CandidateProfileResponse:
    return CandidateProfileResponse(
        id=profile.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        headline=profile.headline,
        bio=profile.bio,
        experience_level=profile.experience_level,
        years_of_experience=profile.years_of_experience,
        education=profile.education,
        preferred_roles=profile.preferred_roles or [],
        preferred_locations=profile.preferred_locations or [],
        expected_salary_min=profile.expected_salary_min,
        expected_salary_max=profile.expected_salary_max,
        salary_currency=profile.salary_currency,
        employment_type_preference=profile.employment_type_preference,
        work_mode_preference=profile.work_mode_preference,
        skills=[CandidateSkillItem.model_validate(s) for s in (profile.skills or [])],
        profile_completion=compute_profile_completion(user, profile),
        updated_at=profile.updated_at,
    )


@router.get("/profile", response_model=CandidateProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CandidateProfileResponse:
    profile = (
        db.query(CandidateProfile)
        .options(joinedload(CandidateProfile.skills))
        .filter(CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        profile = CandidateProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _serialize_profile(current_user, profile)


@router.put("/profile", response_model=CandidateProfileResponse)
def update_profile(
    payload: CandidateProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CandidateProfileResponse:
    profile = (
        db.query(CandidateProfile)
        .options(joinedload(CandidateProfile.skills))
        .filter(CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        profile = CandidateProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()

    updatable_fields = [
        "headline",
        "bio",
        "experience_level",
        "years_of_experience",
        "education",
        "preferred_roles",
        "preferred_locations",
        "expected_salary_min",
        "expected_salary_max",
        "salary_currency",
        "employment_type_preference",
        "work_mode_preference",
    ]
    for field in updatable_fields:
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    if payload.skills is not None:
        db.query(CandidateSkill).filter(CandidateSkill.candidate_id == profile.id).delete()
        seen_names: set[str] = set()
        for item in payload.skills:
            norm = normalize_skill(item.skill_name)
            if not norm or norm.lower() in seen_names:
                continue
            seen_names.add(norm.lower())
            db.add(
                CandidateSkill(
                    candidate_id=profile.id,
                    skill_name=norm,
                    proficiency=item.proficiency,
                    years=item.years,
                )
            )

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)
    return _serialize_profile(current_user, profile)
