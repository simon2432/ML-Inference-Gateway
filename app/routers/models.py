from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.db.models import MLModel, ModelStatus, User
from app.db.session import get_session
from app.schemas.common import PaginatedResponse
from app.schemas.model import ModelCreate, ModelRead
from app.services import model_service

router = APIRouter(prefix="/api/v1/models", tags=["models"])


@router.post("", response_model=ModelRead, status_code=201)
def create_model(
    body: ModelCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> ModelRead:
    return model_service.create_model(session, body)


@router.get("", response_model=PaginatedResponse[ModelRead])
def list_models(
    status: ModelStatus | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=settings.max_limit),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> PaginatedResponse[ModelRead]:
    return model_service.list_models(session, status, limit, offset)
