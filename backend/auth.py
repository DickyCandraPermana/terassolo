"""Multi-role JWT & Argon2id authentication utilities for TerasSolo."""

from __future__ import annotations

import logging
import os
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User

logger = logging.getLogger(__name__)

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
ACCESS_TOKEN_EXPIRE_SECONDS = ACCESS_TOKEN_EXPIRE_MINUTES * 60
REFRESH_TOKEN_EXPIRE_DAYS = 14
REFRESH_COOKIE_NAME = "terassolo_refresh"

_password_hasher = PasswordHasher()
_bearer_scheme = HTTPBearer(auto_error=False)
_EPHEMERAL_JWT_SECRET: Optional[str] = None
_EPHEMERAL_WARNING_LOGGED = False


def _is_jwt_secret_required() -> bool:
    env_name = os.getenv("ENV", "").strip().lower()
    return env_name == "production" or os.getenv("REQUIRE_JWT_SECRET", "").strip().lower() in {"1", "true", "yes"}


def get_jwt_secret() -> str:
    global _EPHEMERAL_JWT_SECRET, _EPHEMERAL_WARNING_LOGGED
    env_secret = os.getenv("JWT_SECRET", "").strip()
    if _is_jwt_secret_required() and len(env_secret) < 32:
        raise RuntimeError("JWT_SECRET minimal 32 karakter wajib di-set pada production.")
    if env_secret:
        return env_secret
    if _EPHEMERAL_JWT_SECRET is None:
        _EPHEMERAL_JWT_SECRET = secrets.token_urlsafe(32)
    if not _EPHEMERAL_WARNING_LOGGED:
        logger.warning("JWT_SECRET tidak di-set; memakai secret sementara per proses.")
        _EPHEMERAL_WARNING_LOGGED = True
    return _EPHEMERAL_JWT_SECRET


def hash_password(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError, VerificationError):
        return False


def _create_jwt(payload: dict[str, Any], expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        **payload,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }
    return jwt.encode(claims, get_jwt_secret(), algorithm=JWT_ALGORITHM)


def create_access_token(user: User) -> str:
    return _create_jwt(
        {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
            "type": "access",
            "tv": int(user.token_version or 1),
            "jti": secrets.token_hex(8),
        },
        timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(user: User) -> str:
    return _create_jwt(
        {
            "sub": str(user.id),
            "type": "refresh",
            "tv": int(user.token_version or 1),
            "jti": secrets.token_hex(16),
        },
        timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )


def set_refresh_cookie(response: Response, user: User) -> None:
    token = create_refresh_token(user)
    is_prod = os.getenv("ENV", "").strip().lower() == "production"
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=is_prod,
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/v1/auth",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE_NAME, path="/api/v1/auth")


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi tidak valid atau telah kedaluwarsa.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    if payload.get("type") != expected_type or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tipe token tidak sesuai.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def _resolve_user_from_token(token: str, db: Session) -> User:
    payload = decode_token(token, "access")
    user = db.get(User, str(payload["sub"]))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Akun pengguna tidak ditemukan atau tidak aktif.",
        )
    if int(payload.get("tv", 1)) != int(user.token_version or 1):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi telah dicabut. Silakan masuk kembali.",
        )
    return user


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autentikasi diperlukan.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _resolve_user_from_token(credentials.credentials, db)


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if credentials is None or not credentials.credentials:
        return None
    try:
        return _resolve_user_from_token(credentials.credentials, db)
    except HTTPException:
        return None


def require_roles(*roles: str) -> Callable[..., User]:
    allowed = set(roles)

    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Peran akun tidak memiliki akses ke fitur ini.",
            )
        return user

    return _checker


def resolve_user_from_refresh_cookie(request: Request, db: Session) -> User:
    raw_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token tidak ditemukan.",
        )
    payload = decode_token(raw_token, "refresh")
    user = db.get(User, str(payload["sub"]))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Akun pengguna tidak ditemukan atau tidak aktif.",
        )
    if int(payload.get("tv", 1)) != int(user.token_version or 1):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi refresh telah dicabut. Silakan masuk kembali.",
        )
    return user


_rate_lock = threading.Lock()
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


def rate_limit(scope: str, max_requests: int, window_seconds: int) -> Callable[..., None]:
    def _limiter(request: Request) -> None:
        if os.getenv("DISABLE_RATE_LIMIT", "").strip() == "1":
            return
        client_ip = request.client.host if request.client else "unknown"
        key = f"{scope}:{client_ip}"
        now = time.monotonic()
        cutoff = now - window_seconds
        with _rate_lock:
            bucket = _rate_buckets[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Terlalu banyak permintaan. Coba beberapa saat lagi.",
                )
            bucket.append(now)

    return _limiter
