def test_create_model_ok(client, token):
    resp = client.post(
        "/api/v1/models",
        json={"name": "my-model", "version": "1.0.0", "description": "Test model"},
        headers=token,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "my-model"
    assert body["version"] == "1.0.0"
    assert body["status"] == "active"
    assert "id" in body
    assert "created_at" in body


def test_create_model_duplicate(client, token):
    payload = {"name": "dup-model", "version": "1.0.0"}
    client.post("/api/v1/models", json=payload, headers=token)
    resp = client.post("/api/v1/models", json=payload, headers=token)
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "MODEL_ALREADY_EXISTS"


def test_create_model_unauthenticated(client):
    resp = client.post("/api/v1/models", json={"name": "x", "version": "1.0.0"})
    assert resp.status_code == 401


def test_create_model_invalid_body(client, token):
    resp = client.post("/api/v1/models", json={}, headers=token)
    assert resp.status_code == 422


def test_list_models_empty(client, token):
    resp = client.get("/api/v1/models", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert body["items"] == []
    assert body["total"] == 0


def test_list_models_returns_created(client, token):
    client.post("/api/v1/models", json={"name": "model-a", "version": "1.0.0"}, headers=token)
    client.post("/api/v1/models", json={"name": "model-b", "version": "1.0.0"}, headers=token)
    resp = client.get("/api/v1/models", headers=token)
    assert resp.status_code == 200
    assert resp.json()["total"] == 2


def test_list_models_filter_by_status(client, token):
    client.post("/api/v1/models", json={"name": "active-m", "version": "1.0.0", "status": "active"}, headers=token)
    client.post("/api/v1/models", json={"name": "deprecated-m", "version": "1.0.0", "status": "deprecated"}, headers=token)

    resp = client.get("/api/v1/models?status=active", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["status"] == "active"


def test_list_models_pagination(client, token):
    for i in range(5):
        client.post("/api/v1/models", json={"name": f"model-{i}", "version": "1.0.0"}, headers=token)

    resp = client.get("/api/v1/models?limit=2&offset=0", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["items"]) == 2
    assert body["total"] == 5
    assert body["limit"] == 2
    assert body["offset"] == 0


def test_list_models_unauthenticated(client):
    resp = client.get("/api/v1/models")
    assert resp.status_code == 401
