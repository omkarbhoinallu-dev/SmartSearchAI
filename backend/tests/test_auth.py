def test_register_login_and_me(client):
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Nair",
            "email": "priya.nair@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    token = data["access_token"]

    # Duplicate registration fails cleanly
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Nair",
            "email": "priya.nair@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert dup.status_code == 409

    # Login succeeds
    login_res = client.post(
        "/api/auth/login",
        json={"email": "priya.nair@example.com", "password": "StrongPassword123!"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["user"]["email"] == "priya.nair@example.com"

    # Protected /me works with token and rejects without token
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["full_name"] == "Priya Nair"

    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401


def test_login_invalid_password(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "demo@smartsearch.ai", "password": "WrongPassword!"},
    )
    assert res.status_code == 401
