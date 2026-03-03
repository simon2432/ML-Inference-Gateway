from sqlmodel import select

from app.db.models import Prediction


def test_predict_ok(client, token, active_model):
    resp = client.post(
        f"/api/v1/predict/{active_model.name}",
        json={"features": [1.0, 2.0, 3.0]},
        headers=token,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["model_name"] == active_model.name
    assert body["model_version"] == active_model.version
    assert 0.0 <= body["score"] <= 1.0
    assert body["label"] in ("positive", "negative")
    assert "request_id" in body
    assert body["latency_ms"] >= 0.0


def test_predict_saves_audit(client, token, active_model, session):
    client.post(
        f"/api/v1/predict/{active_model.name}",
        json={"features": [1.0]},
        headers=token,
    )
    rows = session.exec(select(Prediction)).all()
    assert len(rows) == 1
    assert rows[0].model_name == active_model.name
    assert rows[0].username == "testuser"


def test_predict_model_not_found(client, token):
    resp = client.post(
        "/api/v1/predict/nonexistent-model",
        json={"features": [1.0]},
        headers=token,
    )
    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "MODEL_NOT_FOUND"


def test_predict_empty_features(client, token, active_model):
    resp = client.post(
        f"/api/v1/predict/{active_model.name}",
        json={"features": []},
        headers=token,
    )
    assert resp.status_code == 422


def test_predict_invalid_features_type(client, token, active_model):
    resp = client.post(
        f"/api/v1/predict/{active_model.name}",
        json={"features": ["not", "numbers"]},
        headers=token,
    )
    assert resp.status_code == 422


def test_predict_unauthenticated(client, active_model):
    resp = client.post(
        f"/api/v1/predict/{active_model.name}",
        json={"features": [1.0]},
    )
    assert resp.status_code == 401


def test_predict_deprecated_model_not_used(client, token, session):
    from app.db.models import MLModel, ModelStatus
    deprecated = MLModel(name="old-model", version="0.9.0", status=ModelStatus.deprecated)
    session.add(deprecated)
    session.commit()

    resp = client.post(
        "/api/v1/predict/old-model",
        json={"features": [1.0]},
        headers=token,
    )
    assert resp.status_code == 404
