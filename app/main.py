from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import get_logger, setup_logging
from app.db.init_db import create_db_and_tables, seed_admin_user
from app.routers import auth, models, predict, predictions

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Starting ML Inference Gateway [env=%s]", settings.env)
    create_db_and_tables()
    seed_admin_user()
    yield
    logger.info("Shutting down ML Inference Gateway")


app = FastAPI(
    title="ML Inference Gateway",
    description="Production-grade API for ML model serving, registry and prediction auditing.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(models.router)
app.include_router(predict.router)
app.include_router(predictions.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "hello world"}
