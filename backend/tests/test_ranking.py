from app.models.candidate import CandidateProfile, CandidateSkill
from app.models.job import Job
from app.services.ranking_service import HybridRankingService, RankingWeights
from app.services.skill_extractor import extract_query_intent


def _make_sample_job() -> Job:
    return Job(
        id=1,
        title="Remote Full-Stack Engineer",
        company="Demo Corp",
        description="React, FastAPI, PostgreSQL remote engineering role.",
        required_skills=["React", "FastAPI", "PostgreSQL", "TypeScript"],
        experience_level="Mid",
        min_years_experience=2.0,
        max_years_experience=5.0,
        location="Remote",
        employment_type="Full-time",
        work_mode="Remote",
        application_url="https://example.com/demo",
    )


def test_hybrid_ranking_scores_and_bounds():
    job = _make_sample_job()
    intent = extract_query_intent("Remote jobs requiring React, FastAPI and PostgreSQL")
    service = HybridRankingService()

    breakdown = service.score_job(
        job=job,
        cosine_sim=0.78,
        intent=intent,
        candidate=None,
    )

    assert 0.0 <= breakdown.overall_score <= 100.0
    assert breakdown.semantic_score == 78.0
    assert breakdown.skill_score == 100.0
    assert breakdown.location_score == 100.0
    assert breakdown.employment_type_score == 75.0
    assert set(["React", "FastAPI", "PostgreSQL"]).issubset(set(breakdown.matched_skills))
    assert len(breakdown.reasons) >= 2


def test_hybrid_ranking_custom_weights_normalization():
    job = _make_sample_job()
    intent = extract_query_intent("Remote React FastAPI PostgreSQL")
    weights = RankingWeights(semantic=2.0, skill=2.0, experience=0.0, location=0.0, employment_type=0.0)
    breakdown = HybridRankingService().score_job(
        job=job,
        cosine_sim=0.60,
        intent=intent,
        weights=weights,
    )
    assert abs(breakdown.weights_used["semantic"] - 0.5) < 1e-4
    assert abs(breakdown.weights_used["skill"] - 0.5) < 1e-4
    assert abs(breakdown.overall_score - 80.0) < 1e-2


def test_candidate_profile_matching_boosts_score():
    job = _make_sample_job()
    candidate = CandidateProfile(
        user_id=1,
        experience_level="Mid",
        years_of_experience=3.0,
        preferred_locations=["Remote"],
        employment_type_preference="Full-time",
        work_mode_preference="Remote",
        skills=[
            CandidateSkill(skill_name="React", proficiency="Advanced", years=3.0),
            CandidateSkill(skill_name="FastAPI", proficiency="Advanced", years=2.0),
            CandidateSkill(skill_name="PostgreSQL", proficiency="Intermediate", years=2.0),
            CandidateSkill(skill_name="TypeScript", proficiency="Advanced", years=3.0),
        ],
    )
    breakdown = HybridRankingService().score_job(job=job, cosine_sim=0.70, candidate=candidate)
    assert breakdown.skill_score == 100.0
    assert breakdown.experience_score == 100.0
    assert breakdown.location_score == 100.0
    assert breakdown.employment_type_score == 100.0
    assert breakdown.overall_score == 85.0
