from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.predict import PredictRequest, PredictResponse
from app.services import predict_service

router = APIRouter(prefix="/api/v1/predict", tags=["predict"])


@router.post("/{model_name}", response_model=PredictResponse)
def predict(
    model_name: str,
    body: PredictRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> PredictResponse:
    return predict_service.run_prediction(
        session=session,
        model_name=model_name,
        data=body,
        username=current_user.username,
    )
