from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import PaginatedResponse


class PredictionRead(BaseModel):
    id: int
    request_id: str
    username: str
    model_name: str
    model_version: str
    input_data: str
    output_data: str
    latency_ms: float
    created_at: datetime

    model_config = {"from_attributes": True}


PredictionsListResponse = PaginatedResponse[PredictionRead]
