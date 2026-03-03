from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select, func

from app.core.errors import AppError
from app.core.logging import get_logger
from app.db.models import MLModel, ModelStatus
from app.schemas.model import ModelCreate, ModelRead
from app.schemas.common import PaginatedResponse

logger = get_logger(__name__)


def create_model(session: Session, data: ModelCreate) -> ModelRead:
    logger.info("Creating model name=%s version=%s", data.name, data.version)

    model = MLModel(
        name=data.name,
        version=data.version,
        description=data.description,
        status=data.status,
    )

    session.add(model)
    try:
        session.commit()
        session.refresh(model)
    except IntegrityError:
        session.rollback()
        raise AppError.conflict(
            f"Model '{data.name}' version '{data.version}' already exists",
            code="MODEL_ALREADY_EXISTS",
        )

    logger.info("Model created id=%s name=%s version=%s", model.id, model.name, model.version)
    return ModelRead.model_validate(model)


def list_models(
    session: Session,
    status: ModelStatus | None,
    limit: int,
    offset: int,
) -> PaginatedResponse[ModelRead]:
    query = select(MLModel)
    count_query = select(func.count()).select_from(MLModel)

    if status is not None:
        query = query.where(MLModel.status == status)
        count_query = count_query.where(MLModel.status == status)

    total = session.exec(count_query).one()
    models = session.exec(query.offset(offset).limit(limit)).all()

    return PaginatedResponse[ModelRead](
        items=[ModelRead.model_validate(m) for m in models],
        total=total,
        limit=limit,
        offset=offset,
    )
