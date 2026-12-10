from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from app.core.config import get_settings
from app.models.candidate import CandidateProfile
from app.models.job import Job
from app.services.skill_extractor import QueryIntent, normalize_skill

EXPERIENCE_ORDER: Dict[str, int] = {
    "Entry": 0,
    "Intern": 0,
    "Junior": 1,
    "Mid": 2,
    "Senior": 3,
    "Lead": 4,
}


@dataclass
class RankingWeights:
    semantic: float = 0.50
    skill: float = 0.25
    experience: float = 0.10
    location: float = 0.10
    employment_type: float = 0.05

    @classmethod
    def from_settings(cls) -> "RankingWeights":
        settings = get_settings()
        return cls(
            semantic=settings.weight_semantic,
            skill=settings.weight_skill,
            experience=settings.weight_experience,
            location=settings.weight_location,
            employment_type=settings.weight_employment_type,
        ).normalized()

    def normalized(self) -> "RankingWeights":
        values = [
            max(0.0, self.semantic),
            max(0.0, self.skill),
            max(0.0, self.experience),
            max(0.0, self.location),
            max(0.0, self.employment_type),
        ]
        total = sum(values)
        if total <= 0:
            return RankingWeights()
        return RankingWeights(
            semantic=values[0] / total,
            skill=values[1] / total,
            experience=values[2] / total,
            location=values[3] / total,
            employment_type=values[4] / total,
        )


@dataclass
class MatchBreakdown:
    overall_score: float
    semantic_score: float
    skill_score: float
    experience_score: float
    location_score: float
    employment_type_score: float
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    reasons: List[str] = field(default_factory=list)
    weights_used: Dict[str, float] = field(default_factory=dict)


class HybridRankingService:
    """Computes transparent 0-100 hybrid match scores and human-readable recommendation reasons."""

    def score_job(
        self,
        job: Job,
        cosine_sim: float,
        intent: Optional[QueryIntent] = None,
        candidate: Optional[CandidateProfile] = None,
        explicit_location: Optional[str] = None,
        explicit_work_mode: Optional[str] = None,
        explicit_employment_type: Optional[str] = None,
        explicit_experience_level: Optional[str] = None,
        weights: Optional[RankingWeights] = None,
    ) -> MatchBreakdown:
        w = (weights or RankingWeights.from_settings()).normalized()

        # 1. Semantic similarity (0-100)
        clamped_cos = max(0.0, min(1.0, float(cosine_sim)))
        semantic_score = round(clamped_cos * 100.0, 2)

        # 2. Technical skill match (0-100)
        skill_score, matched_skills, missing_skills = self._compute_skill_score(
            job=job, intent=intent, candidate=candidate
        )

        # 3. Experience compatibility (0-100)
        experience_score, exp_reason = self._compute_experience_score(
            job=job,
            intent=intent,
            candidate=candidate,
            explicit_experience_level=explicit_experience_level,
        )

        # 4. Location and work mode compatibility (0-100)
        location_score, loc_reason = self._compute_location_score(
            job=job,
            intent=intent,
            candidate=candidate,
            explicit_location=explicit_location,
            explicit_work_mode=explicit_work_mode,
        )

        # 5. Employment type compatibility (0-100)
        emp_score, emp_reason = self._compute_employment_type_score(
            job=job,
            intent=intent,
            candidate=candidate,
            explicit_employment_type=explicit_employment_type,
        )

        overall = (
            w.semantic * semantic_score
            + w.skill * skill_score
            + w.experience * experience_score
            + w.location * location_score
            + w.employment_type * emp_score
        )
        overall_score = round(max(0.0, min(100.0, overall)), 2)

        reasons = self._build_reasons(
            semantic_score=semantic_score,
            matched_skills=matched_skills,
            job_skills=job.required_skills or [],
            exp_reason=exp_reason,
            loc_reason=loc_reason,
            emp_reason=emp_reason,
        )

        return MatchBreakdown(
            overall_score=overall_score,
            semantic_score=semantic_score,
            skill_score=round(skill_score, 2),
            experience_score=round(experience_score, 2),
            location_score=round(location_score, 2),
            employment_type_score=round(emp_score, 2),
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            reasons=reasons,
            weights_used={
                "semantic": round(w.semantic, 4),
                "skill": round(w.skill, 4),
                "experience": round(w.experience, 4),
                "location": round(w.location, 4),
                "employment_type": round(w.employment_type, 4),
            },
        )

    def _compute_skill_score(
        self,
        job: Job,
        intent: Optional[QueryIntent],
        candidate: Optional[CandidateProfile],
    ) -> Tuple[float, List[str], List[str]]:
        job_skills = [normalize_skill(s) for s in (job.required_skills or []) if s]
        job_skill_map = {s.lower(): s for s in job_skills}

        query_skills = [normalize_skill(s) for s in (intent.skills if intent else []) if s]
        candidate_skills = (
            [normalize_skill(cs.skill_name) for cs in (candidate.skills or []) if cs.skill_name]
            if candidate
            else []
        )

        query_set = {s.lower() for s in query_skills}
        cand_set = {s.lower() for s in candidate_skills}
        combined_ref = query_set | cand_set

        matched = [display for key, display in job_skill_map.items() if key in combined_ref]
        missing = [display for key, display in job_skill_map.items() if key not in combined_ref]

        if not job_skill_map:
            return 60.0, [], []

        if query_set and cand_set:
            q_hits = len(query_set & set(job_skill_map.keys()))
            q_ratio = q_hits / len(query_set)
            c_hits = len(cand_set & set(job_skill_map.keys()))
            c_ratio = c_hits / len(job_skill_map)
            score = (0.75 * q_ratio + 0.25 * c_ratio) * 100.0
        elif query_set:
            q_hits = len(query_set & set(job_skill_map.keys()))
            score = (q_hits / len(query_set)) * 100.0
        elif cand_set:
            c_hits = len(cand_set & set(job_skill_map.keys()))
            score = (c_hits / len(job_skill_map)) * 100.0
        else:
            score = 50.0

        return min(100.0, score), matched, missing

    def _compute_experience_score(
        self,
        job: Job,
        intent: Optional[QueryIntent],
        candidate: Optional[CandidateProfile],
        explicit_experience_level: Optional[str],
    ) -> Tuple[float, Optional[str]]:
        target_level = (
            explicit_experience_level
            or (intent.experience_level if intent else None)
            or (candidate.experience_level if candidate else None)
        )
        candidate_years = candidate.years_of_experience if candidate else None

        if not target_level and candidate_years is None:
            return 75.0, None

        job_rank = EXPERIENCE_ORDER.get(job.experience_level, 1)
        if target_level:
            target_rank = EXPERIENCE_ORDER.get(target_level, 1)
            diff = abs(job_rank - target_rank)
            if diff == 0:
                return 100.0, f"Experience level ({job.experience_level}) directly matches your target"
            if diff == 1:
                return 70.0, f"Experience level ({job.experience_level}) is adjacent to your target ({target_level})"
            if diff == 2:
                return 35.0, None
            return 15.0, None

        if candidate_years is not None:
            min_y = job.min_years_experience or 0.0
            max_y = job.max_years_experience if job.max_years_experience is not None else min_y + 4.0
            if min_y <= candidate_years <= max_y:
                return 100.0, f"Your {candidate_years:g} yrs experience fits the {min_y:g}-{max_y:g} yrs requirement"
            gap = min(abs(candidate_years - min_y), abs(candidate_years - max_y))
            score = max(20.0, 100.0 - gap * 20.0)
            return score, None

        return 75.0, None

    def _compute_location_score(
        self,
        job: Job,
        intent: Optional[QueryIntent],
        candidate: Optional[CandidateProfile],
        explicit_location: Optional[str],
        explicit_work_mode: Optional[str],
    ) -> Tuple[float, Optional[str]]:
        desired_mode = (
            explicit_work_mode
            or (intent.work_mode if intent else None)
            or (candidate.work_mode_preference if candidate and candidate.work_mode_preference != "Any" else None)
        )
        desired_locations: List[str] = []
        if explicit_location:
            desired_locations.append(explicit_location)
        elif intent and intent.location:
            desired_locations.append(intent.location)
        elif candidate and candidate.preferred_locations:
            desired_locations.extend(candidate.preferred_locations)

        job_loc_lower = (job.location or "").lower()
        job_mode_lower = (job.work_mode or "").lower()

        loc_hit = any(loc.lower() in job_loc_lower for loc in desired_locations if loc)
        mode_hit = bool(desired_mode and desired_mode.lower() == job_mode_lower)

        if not desired_mode and not desired_locations:
            return 75.0, None

        if desired_mode and desired_mode.lower() == "remote":
            if job_mode_lower == "remote":
                return 100.0, "Remote work mode matches your preference"
            if loc_hit:
                return 65.0, f"Located in {job.location} ({job.work_mode})"
            return 20.0, None

        if loc_hit and (mode_hit or not desired_mode):
            return 100.0, f"Location ({job.location}) and work mode ({job.work_mode}) align with your preferences"
        if loc_hit:
            return 85.0, f"Location ({job.location}) matches your preferred city"
        if job_mode_lower == "remote":
            return 80.0, "Remote-friendly role accessible from your location"
        if mode_hit:
            return 65.0, f"{job.work_mode} arrangement matches your work mode preference"
        return 25.0, None

    def _compute_employment_type_score(
        self,
        job: Job,
        intent: Optional[QueryIntent],
        candidate: Optional[CandidateProfile],
        explicit_employment_type: Optional[str],
    ) -> Tuple[float, Optional[str]]:
        desired_type = (
            explicit_employment_type
            or (intent.employment_type if intent else None)
            or (candidate.employment_type_preference if candidate else None)
        )
        if not desired_type or desired_type.lower() == "any":
            return 75.0, None

        if job.employment_type.lower() == desired_type.lower():
            return 100.0, f"{job.employment_type} role matches your employment preference"
        if desired_type.lower() == "full-time" and job.employment_type.lower() == "contract":
            return 50.0, None
        return 20.0, None

    def _build_reasons(
        self,
        semantic_score: float,
        matched_skills: List[str],
        job_skills: List[str],
        exp_reason: Optional[str],
        loc_reason: Optional[str],
        emp_reason: Optional[str],
    ) -> List[str]:
        reasons: List[str] = []
        if semantic_score >= 60:
            reasons.append(f"Strong semantic alignment with your search intent ({semantic_score:.0f}%)")
        elif semantic_score >= 40:
            reasons.append(f"Relevant semantic context match ({semantic_score:.0f}%)")

        if matched_skills:
            shown = ", ".join(matched_skills[:5])
            suffix = f" (+{len(matched_skills) - 5} more)" if len(matched_skills) > 5 else ""
            reasons.append(f"Matches {len(matched_skills)}/{max(1, len(job_skills))} required skills: {shown}{suffix}")

        if exp_reason:
            reasons.append(exp_reason)
        if loc_reason:
            reasons.append(loc_reason)
        if emp_reason:
            reasons.append(emp_reason)

        if not reasons:
            reasons.append("General domain alignment across title and job description")
        return reasons
