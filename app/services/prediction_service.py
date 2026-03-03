from sqlmodel import Session, func, select

from app.core.config import settings
from app.core.logging import get_logger
from app.db.models import Prediction, User
from app.schemas.common import PaginatedResponse
from app.schemas.prediction import PredictionRead

logger = get_logger(__name__)


def list_predictions(
    session: Session,
    current_user: User,
    model_name: str | None,
    limit: int,
    offset: int,
) -> PaginatedResponse[PredictionRead]:
    limit = min(limit, settings.max_limit)

    base_filter = Prediction.username == current_user.username

    query = select(Prediction).where(base_filter)
    count_query = select(func.count()).select_from(Prediction).where(base_filter)

    if model_name is not None:
        query = query.where(Prediction.model_name == model_name)
        count_query = count_query.where(Prediction.model_name == model_name)

    query = query.order_by(Prediction.created_at.desc())

    total = session.exec(count_query).one()
    rows = session.exec(query.offset(offset).limit(limit)).all()

    logger.info(
        "Listing predictions user=%s model_name=%s total=%d limit=%d offset=%d",
        current_user.username, model_name, total, limit, offset,
    )

    return PaginatedResponse[PredictionRead](
        items=[PredictionRead.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )
