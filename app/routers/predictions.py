from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.prediction import PredictionsListResponse
from app.services import prediction_service

router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])


@router.get("", response_model=PredictionsListResponse)
def list_predictions(
    model_name: str | None = Query(default=None, description="Filter by model name"),
    limit: int = Query(default=20, ge=1, le=settings.max_limit),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> PredictionsListResponse:
    return prediction_service.list_predictions(
        session=session,
        current_user=current_user,
        model_name=model_name,
        limit=limit,
        offset=offset,
    )
