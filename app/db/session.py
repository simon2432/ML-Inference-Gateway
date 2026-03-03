from collections.abc import Generator

from sqlmodel import Session, create_engine

from app.core.config import settings

connect_args = {"check_same_thread": False} if "sqlite" in settings.database_url else {}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    echo=settings.env == "dev",
)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
