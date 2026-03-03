from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.core.errors import AppError
from app.core.security import create_access_token, verify_password
from app.db.models import User
from app.db.session import get_session
from app.schemas.auth import TokenRequest, TokenResponse

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
def login(body: TokenRequest, session: Session = Depends(get_session)) -> TokenResponse:
    user = session.exec(select(User).where(User.username == body.username)).first()

    if user is None or not verify_password(body.password, user.hashed_password):
        raise AppError.unauthorized("Invalid username or password")

    if not user.is_active:
        raise AppError.forbidden("User account is disabled")

    token, expires_in = create_access_token(subject=user.username)
    return TokenResponse(access_token=token, expires_in=expires_in)
