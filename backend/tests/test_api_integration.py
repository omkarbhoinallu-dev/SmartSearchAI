def _get_demo_headers(client) -> dict:
    res = client.post(
        "/api/auth/login",
        json={"email": "demo@smartsearch.ai", "password": "DemoPass123!"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_jobs_list_detail_and_crud(client):
    headers = _get_demo_headers(client)

    list_res = client.get("/api/jobs?page=1&page_size=5")
    assert list_res.status_code == 200
    payload = list_res.json()
    assert payload["total"] >= 20
    assert len(payload["items"]) == 5

    # Create job -> generates embedding automatically
    create_res = client.post(
        "/api/jobs",
        headers=headers,
        json={
            "title": "Test AI Search Engineer",
            "company": "Integration Labs",
            "description": "Building semantic search with FastAPI, pgvector, and SentenceTransformers.",
            "required_skills": ["Python", "FastAPI", "pgvector"],
            "experience_level": "Junior",
            "min_years_experience": 1.0,
            "max_years_experience": 3.0,
            "location": "Remote",
            "salary_min": 70000,
            "salary_max": 95000,
            "employment_type": "Full-time",
            "work_mode": "Remote",
        },
    )
    assert create_res.status_code == 201
    created_id = create_res.json()["id"]

    # Detail with auth includes match breakdown
    detail_res = client.get(f"/api/jobs/{created_id}", headers=headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["match_breakdown"] is not None

    # Update & Delete
    upd_res = client.put(
        f"/api/jobs/{created_id}",
        headers=headers,
        json={"title": "Updated AI Search Engineer"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["title"] == "Updated AI Search Engineer"

    del_res = client.delete(f"/api/jobs/{created_id}", headers=headers)
    assert del_res.status_code == 204


def test_search_saved_applications_recommendations_analytics(client):
    headers = _get_demo_headers(client)

    # Hybrid Search API
    search_res = client.post(
        "/api/search/hybrid",
        headers=headers,
        json={"query": "Remote jobs requiring React, FastAPI and PostgreSQL", "limit": 5},
    )
    assert search_res.status_code == 200
    search_data = search_res.json()
    assert search_data["total_results"] > 0
    target_job_id = search_data["results"][-1]["job"]["id"]

    # Search history recorded
    hist_res = client.get("/api/search/history", headers=headers)
    assert hist_res.status_code == 200
    assert len(hist_res.json()) >= 1

    # Save and unsave job
    save_res = client.post(f"/api/saved-jobs/{target_job_id}", headers=headers, json={"notes": "Interesting"})
    assert save_res.status_code == 201
    saved_list = client.get("/api/saved-jobs", headers=headers)
    assert any(item["job_id"] == target_job_id for item in saved_list.json())
    del_save = client.delete(f"/api/saved-jobs/{target_job_id}", headers=headers)
    assert del_save.status_code == 204

    # Apply and update application status
    apply_res = client.post(
        f"/api/applications/{target_job_id}",
        headers=headers,
        json={"cover_note": "Excited to contribute!"},
    )
    if apply_res.status_code == 201:
        app_id = apply_res.json()["id"]
        upd_app = client.put(
            f"/api/applications/{app_id}",
            headers=headers,
            json={"status": "interviewing"},
        )
        assert upd_app.status_code == 200
        assert upd_app.json()["status"] == "interviewing"

    # Candidate profile update
    prof_res = client.put(
        "/api/candidates/profile",
        headers=headers,
        json={"headline": "AI & Python Developer", "years_of_experience": 1.5},
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["headline"] == "AI & Python Developer"

    # Recommendations
    rec_res = client.get("/api/recommendations?limit=4", headers=headers)
    assert rec_res.status_code == 200
    assert rec_res.json()["total"] > 0

    # Analytics Dashboard
    ana_res = client.get("/api/analytics/dashboard", headers=headers)
    assert ana_res.status_code == 200
    ana = ana_res.json()
    assert ana["total_jobs"] >= 20
    assert ana["total_searches"] >= 1
    assert len(ana["market_skill_demand"]) > 0
