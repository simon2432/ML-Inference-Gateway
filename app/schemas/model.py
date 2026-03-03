from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.db.models import ModelStatus


class ModelCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    version: str = Field(..., min_length=1, max_length=32)
    description: Optional[str] = Field(default=None, max_length=512)
    status: ModelStatus = ModelStatus.active


class ModelRead(BaseModel):
    id: int
    name: str
    version: str
    description: Optional[str]
    status: ModelStatus
    created_at: datetime

    model_config = {"from_attributes": True}
