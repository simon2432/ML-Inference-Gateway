from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlmodel import Session, select

from app.core.errors import AppError
from app.core.security import decode_access_token
from app.db.models import User
from app.db.session import get_session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:
    try:
        username = decode_access_token(token)
    except JWTError:
        raise AppError.unauthorized("Token is invalid or expired")

    user = session.exec(select(User).where(User.username == username)).first()
    if user is None:
        raise AppError.unauthorized("User not found")
    if not user.is_active:
        raise AppError.forbidden("User account is disabled")

    return user
