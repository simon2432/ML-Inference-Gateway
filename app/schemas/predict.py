from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    features: list[float] = Field(..., min_length=1, max_length=512)
    model_version: str | None = Field(default=None, max_length=32)


class PredictResponse(BaseModel):
    request_id: str
    model_name: str
    model_version: str
    score: float
    label: str
    latency_ms: float
