from app.services.semantic_search import SemanticSearchService


def test_query_python_ml(db_session):
    svc = SemanticSearchService()
    results, intent = svc.search_hybrid(
        db=db_session,
        query_text="I want a Python developer job with machine learning skills.",
        limit=5,
        log_history=False,
    )
    assert len(results) > 0
    assert "Python" in intent.skills
    assert "Machine Learning" in intent.skills
    top_skills = set(results[0].job.required_skills)
    assert "Python" in top_skills or "Machine Learning" in top_skills


def test_query_pune_internships(db_session):
    svc = SemanticSearchService()
    results, intent = svc.search_hybrid(
        db=db_session,
        query_text="Find entry-level software engineering internships in Pune.",
        limit=5,
        log_history=False,
    )
    assert len(results) > 0
    assert intent.location == "Pune"
    assert intent.employment_type == "Internship"
    top_job = results[0].job
    assert "Pune" in top_job.location
    assert top_job.employment_type == "Internship"


def test_query_remote_react_fastapi_postgres(db_session):
    svc = SemanticSearchService()
    results, intent = svc.search_hybrid(
        db=db_session,
        query_text="Remote jobs requiring React, FastAPI and PostgreSQL.",
        limit=5,
        log_history=False,
    )
    assert len(results) > 0
    assert intent.work_mode == "Remote"
    top_job = results[0].job
    assert top_job.work_mode == "Remote"
    assert {"React", "FastAPI", "PostgreSQL"}.issubset(set(top_job.required_skills))


def test_query_ai_engineer_fresh_graduates(db_session):
    svc = SemanticSearchService()
    results, intent = svc.search_hybrid(
        db=db_session,
        query_text="AI engineer roles suitable for fresh graduates.",
        limit=5,
        log_history=False,
    )
    assert len(results) > 0
    assert intent.experience_level == "Entry"
    top_levels = [r.job.experience_level for r in results[:3]]
    assert "Entry" in top_levels
