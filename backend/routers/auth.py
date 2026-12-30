"""Multi-role authentication endpoints for TerasSolo."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth import (
    ACCESS_TOKEN_EXPIRE_SECONDS,
    clear_refresh_cookie,
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    rate_limit,
    resolve_user_from_refresh_cookie,
    set_refresh_cookie,
    verify_password,
)
from backend.db import get_db
from backend.models import User
from backend.schemas import AuthResponse, LoginRequest, RegisterRequest, UserOut

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,  # type: ignore[arg-type]
        phone=user.phone,
        agency_name=user.agency_name,
        is_active=user.is_active,
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("auth_register", 20, 60))],
)
def register(
    payload: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthResponse:
    email_norm = payload.email.strip().lower()
    if "@" not in email_norm or "." not in email_norm.split("@")[-1]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Format email tidak valid.")

    existing = db.scalar(select(User).where(func.lower(User.email) == email_norm))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email sudah terdaftar. Silakan masuk atau gunakan email lain.",
        )

    user = User(
        email=email_norm,
        full_name=payload.full_name.strip() or email_norm.split("@")[0].title(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        phone=payload.phone.strip(),
        agency_name=payload.agency_name.strip() if payload.role == "agent" else "",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    set_refresh_cookie(response, user)
    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_SECONDS,
        user=_to_user_out(user),
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    dependencies=[Depends(rate_limit("auth_login", 30, 60))],
)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthResponse:
    email_norm = payload.email.strip().lower()
    user = db.scalar(select(User).where(func.lower(User.email) == email_norm))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi tidak sesuai.",
        )

    set_refresh_cookie(response, user)
    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_SECONDS,
        user=_to_user_out(user),
    )


@router.post("/refresh", response_model=AuthResponse)
def refresh_session(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthResponse:
    user = resolve_user_from_refresh_cookie(request, db)
    set_refresh_cookie(response, user)
    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_SECONDS,
        user=_to_user_out(user),
    )


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    target = user
    if target is None:
        try:
            target = resolve_user_from_refresh_cookie(request, db)
        except HTTPException:
            target = None
    if target is not None:
        target.token_version = int(target.token_version or 1) + 1
        db.commit()
    clear_refresh_cookie(response)
    return {"status": "ok"}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return _to_user_out(user)
