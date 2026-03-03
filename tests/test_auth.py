def test_login_ok(client, test_user):
    resp = client.post(
        "/api/v1/auth/token",
        json={"username": "testuser", "password": "secret"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"
    assert body["expires_in"] > 0


def test_login_wrong_password(client, test_user):
    resp = client.post(
        "/api/v1/auth/token",
        json={"username": "testuser", "password": "wrong"},
    )
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "UNAUTHORIZED"


def test_login_unknown_user(client):
    resp = client.post(
        "/api/v1/auth/token",
        json={"username": "nobody", "password": "secret"},
    )
    assert resp.status_code == 401


def test_login_missing_fields(client):
    resp = client.post("/api/v1/auth/token", json={})
    assert resp.status_code == 422
