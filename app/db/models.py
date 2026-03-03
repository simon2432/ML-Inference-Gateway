from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class ModelStatus(str, Enum):
    active = "active"
    deprecated = "deprecated"
    archived = "archived"


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=64)
    hashed_password: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MLModel(SQLModel, table=True):
    __tablename__ = "ml_models"
    __table_args__ = (UniqueConstraint("name", "version", name="uq_ml_models_name_version"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=128)
    version: str = Field(max_length=32)
    description: Optional[str] = Field(default=None, max_length=512)
    status: ModelStatus = Field(default=ModelStatus.active)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Prediction(SQLModel, table=True):
    __tablename__ = "predictions"

    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: str = Field(index=True, max_length=36)
    username: str = Field(max_length=64)
    model_name: str = Field(index=True, max_length=128)
    model_version: str = Field(max_length=32)
    input_data: str
    output_data: str
    latency_ms: float
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
