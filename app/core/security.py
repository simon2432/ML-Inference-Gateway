from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(subject: str) -> tuple[str, int]:
    """Returns (encoded_jwt, expires_in_seconds)."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_min)
    payload = {
        "sub": subject,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_alg)
    expires_in_seconds = settings.jwt_expire_min * 60
    return token, expires_in_seconds


def decode_access_token(token: str) -> str:
    """Decode token and return the subject (username). Raises JWTError if invalid."""
    payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
    subject: str | None = payload.get("sub")
    if subject is None:
        raise JWTError("Missing subject in token")
    return subject
