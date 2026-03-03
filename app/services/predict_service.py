import json
import math
import time
import uuid

from sqlmodel import Session, select

from app.core.errors import AppError
from app.core.logging import get_logger
from app.db.models import MLModel, ModelStatus, Prediction
from app.schemas.predict import PredictRequest, PredictResponse

logger = get_logger(__name__)


def _mock_predict(features: list[float]) -> tuple[float, str]:
    mean = sum(features) / len(features)
    score = round(1.0 / (1.0 + math.exp(-mean)), 6)
    label = "positive" if score >= 0.5 else "negative"
    return score, label


def _resolve_model(session: Session, model_name: str, model_version: str | None) -> MLModel:
    # If version is specified, match exactly. Otherwise return the latest active version.
    query = (
        select(MLModel)
        .where(MLModel.name == model_name)
        .where(MLModel.status == ModelStatus.active)
    )

    if model_version:
        query = query.where(MLModel.version == model_version)

    query = query.order_by(MLModel.created_at.desc())

    model = session.exec(query).first()

    if model is None:
        detail = (
            f"No active version '{model_version}' found for model '{model_name}'"
            if model_version
            else f"No active version found for model '{model_name}'"
        )
        raise AppError.not_found(detail, code="MODEL_NOT_FOUND")

    return model


def run_prediction(
    session: Session,
    model_name: str,
    data: PredictRequest,
    username: str,
) -> PredictResponse:
    model = _resolve_model(session, model_name, data.model_version)

    request_id = str(uuid.uuid4())

    logger.info(
        "Running prediction request_id=%s model=%s version=%s features_len=%d user=%s",
        request_id, model.name, model.version, len(data.features), username,
    )

    start = time.monotonic()
    score, label = _mock_predict(data.features)
    latency_ms = round((time.monotonic() - start) * 1000, 3)

    audit = Prediction(
        request_id=request_id,
        username=username,
        model_name=model.name,
        model_version=model.version,
        input_data=json.dumps({"features": data.features}),
        output_data=json.dumps({"score": score, "label": label}),
        latency_ms=latency_ms,
    )
    session.add(audit)
    session.commit()

    logger.info(
        "Prediction done request_id=%s score=%.4f label=%s latency_ms=%.3f",
        request_id, score, label, latency_ms,
    )

    return PredictResponse(
        request_id=request_id,
        model_name=model.name,
        model_version=model.version,
        score=score,
        label=label,
        latency_ms=latency_ms,
    )
