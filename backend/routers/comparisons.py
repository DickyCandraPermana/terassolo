"""Saved zone comparisons router for authenticated users (ENT-PG-06)."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth import get_current_user
from backend.db import get_db
from backend.models import SavedComparison, User
from backend.schemas import AnchorPointInput, SavedComparisonCreate, SavedComparisonOut

router = APIRouter(prefix="/api/v1/comparisons", tags=["comparisons"])


def _to_out(item: SavedComparison) -> SavedComparisonOut:
    try:
        h3_ids = json.loads(item.h3_ids_json or "[]")
    except json.JSONDecodeError:
        h3_ids = []
    try:
        anchors_raw = json.loads(item.anchors_json or "[]")
        anchors = [AnchorPointInput.model_validate(a) for a in anchors_raw if isinstance(a, dict)]
    except Exception:
        anchors = []
    return SavedComparisonOut(
        id=item.id,
        user_id=item.user_id,
        label=item.label,
        profile=item.profile,  # type: ignore[arg-type]
        h3_ids=[str(x) for x in h3_ids][:3],
        anchors=anchors[:4],
        notes=item.notes or "",
        created_at=item.created_at.isoformat() if item.created_at else "",
    )


@router.get("", response_model=list[SavedComparisonOut])
def list_saved_comparisons(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SavedComparisonOut]:
    rows = db.scalars(
        select(SavedComparison)
        .where(SavedComparison.user_id == user.id)
        .order_by(SavedComparison.created_at.desc())
        .limit(20)
    ).all()
    return [_to_out(r) for r in rows]


@router.post("", response_model=SavedComparisonOut, status_code=status.HTTP_201_CREATED)
def create_saved_comparison(
    payload: SavedComparisonCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedComparisonOut:
    item = SavedComparison(
        user_id=user.id,
        label=payload.label.strip(),
        profile=payload.profile,
        h3_ids_json=json.dumps(payload.h3_ids[:3]),
        anchors_json=json.dumps([a.model_dump() for a in payload.anchors[:4]], ensure_ascii=False),
        notes=payload.notes.strip(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _to_out(item)


@router.delete("/{comparison_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_saved_comparison(
    comparison_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    item = db.get(SavedComparison, comparison_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Perbandingan tersimpan tidak ditemukan.")
    if item.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Anda tidak memiliki akses menghapus perbandingan ini.")
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
