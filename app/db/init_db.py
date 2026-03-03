from sqlmodel import SQLModel, Session, select

from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import hash_password
from app.db import models  # noqa: F401  - registers models in SQLModel metadata
from app.db.models import User
from app.db.session import engine

logger = get_logger(__name__)


def create_db_and_tables() -> None:
    logger.info("Creating database tables if not exist")
    SQLModel.metadata.create_all(engine)
    logger.info("Database ready")


def seed_admin_user() -> None:
    if settings.env not in ("dev", "test"):
        return

    with Session(engine) as session:
        existing = session.exec(select(User).where(User.username == "admin")).first()
        if existing:
            logger.info("Admin user already exists, skipping seed")
            return

        admin = User(
            username="admin",
            hashed_password=hash_password("admin"),
        )
        session.add(admin)
        session.commit()
        logger.info("Dev admin user created (username=admin password=admin)")
