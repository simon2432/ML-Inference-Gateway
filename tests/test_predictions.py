def _make_prediction(client, token, model_name, features=None):
    """Helper: fire a prediction request and return response."""
    return client.post(
        f"/api/v1/predict/{model_name}",
        json={"features": features or [1.0, 2.0]},
        headers=token,
    )


def test_list_predictions_empty(client, token):
    resp = client.get("/api/v1/predictions", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert body["items"] == []
    assert body["total"] == 0


def test_list_predictions_returns_own(client, token, active_model):
    _make_prediction(client, token, active_model.name)
    _make_prediction(client, token, active_model.name)

    resp = client.get("/api/v1/predictions", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert all(p["model_name"] == active_model.name for p in body["items"])


def test_list_predictions_filter_by_model(client, token, session):
    from app.db.models import MLModel, ModelStatus
    m1 = MLModel(name="model-x", version="1.0.0", status=ModelStatus.active)
    m2 = MLModel(name="model-y", version="1.0.0", status=ModelStatus.active)
    session.add(m1)
    session.add(m2)
    session.commit()

    _make_prediction(client, token, "model-x")
    _make_prediction(client, token, "model-x")
    _make_prediction(client, token, "model-y")

    resp = client.get("/api/v1/predictions?model_name=model-x", headers=token)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert all(p["model_name"] == "model-x" for p in body["items"])


def test_list_predictions_pagination(client, token, active_model):
    for _ in range(5):
        _make_prediction(client, token, active_model.name)

    page1 = client.get("/api/v1/predictions?limit=2&offset=0", headers=token).json()
    page2 = client.get("/api/v1/predictions?limit=2&offset=2", headers=token).json()

    assert page1["total"] == 5
    assert len(page1["items"]) == 2
    assert page2["total"] == 5
    assert len(page2["items"]) == 2
    # No overlap between pages
    ids_p1 = {p["id"] for p in page1["items"]}
    ids_p2 = {p["id"] for p in page2["items"]}
    assert ids_p1.isdisjoint(ids_p2)


def test_list_predictions_respects_max_limit(client, token, active_model):
    resp = client.get("/api/v1/predictions?limit=999", headers=token)
    assert resp.status_code == 422


def test_list_predictions_ordered_desc(client, token, active_model):
    for _ in range(3):
        _make_prediction(client, token, active_model.name)

    resp = client.get("/api/v1/predictions", headers=token)
    items = resp.json()["items"]
    dates = [p["created_at"] for p in items]
    assert dates == sorted(dates, reverse=True)


def test_list_predictions_unauthenticated(client):
    resp = client.get("/api/v1/predictions")
    assert resp.status_code == 401
