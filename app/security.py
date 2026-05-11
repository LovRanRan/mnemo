from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.hash import argon2

from app.config import settings


def hash_password(plain_password: str) -> str:
    return str(argon2.hash(plain_password))  # type: ignore[no-untyped-call]


def verify_password(plain_password: str, password_hash: str) -> bool:
    return bool(argon2.verify(plain_password, password_hash))  # type: ignore[no-untyped-call]


def _create_token(user_id: int, token_type: str, expires_delta: timedelta) -> str:
    expire_at = datetime.now(UTC) + expires_delta
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "exp": expire_at,
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def create_access_token(user_id: int) -> str:
    return _create_token(
        user_id, 
        "access",
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        )


def create_refresh_token(user_id: int) -> str:
    return _create_token(
        user_id, 
        "refresh", 
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )


def decode_token(token: str, expected_type: str) -> int:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid token") from exc
    token_type = payload.get("type")
    if not isinstance(token_type, str) or token_type != expected_type:
        raise ValueError("Invalid token type")
    subject = payload.get("sub")
    if not isinstance(subject, str):
        raise ValueError("Invalid token subject")

    try:
        user_id = int(subject)
    except ValueError as exc:
        raise ValueError("Invalid token subject") from exc
    
    return user_id