import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.security import hash_password
from app.db.models import MLModel, ModelStatus, User
from app.db.session import get_session
from app.main import app

TEST_DATABASE_URL = "sqlite://"


@pytest.fixture()
def engine():
    # StaticPool keeps a single connection so all code in a test shares
    # the same in-memory database instead of getting separate empty ones.
    test_engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)
    yield test_engine
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture()
def session(engine):
    with Session(engine) as s:
        yield s


@pytest.fixture()
def client(engine):
    def override_get_session():
        with Session(engine) as s:
            yield s

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def test_user(session) -> User:
    user = User(username="testuser", hashed_password=hash_password("secret"))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture()
def token(client, test_user) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/token",
        json={"username": "testuser", "password": "secret"},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture()
def active_model(session) -> MLModel:
    model = MLModel(name="test-model", version="1.0.0", status=ModelStatus.active)
    session.add(model)
    session.commit()
    session.refresh(model)
    return model
