"""Admin moderation and curated anchor landmark CRUD endpoints."""

from __future__ import annotations

import json
from typing import Optional

import h3
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth import require_roles
from backend.db import get_db
from backend.models import AnchorLandmark, LeadClick, NLQueryLog, PropertyListing, User
from backend.routers.listings import _serialize_listing
from backend.schemas import (
    AnchorLandmarkCreate,
    AnchorLandmarkOut,
    AnchorLandmarkUpdate,
    ModerationPayload,
    ModerationStatusType,
    NLHealthResponse,
    PropertyListingOut,
)
from backend.services.spatial import haversine_m

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def _to_anchor_out(a: AnchorLandmark) -> AnchorLandmarkOut:
    try:
        aliases = json.loads(a.aliases_json or "[]")
    except json.JSONDecodeError:
        aliases = []
    return AnchorLandmarkOut(
        id=a.id,
        slug=a.slug,
        name=a.name,
        aliases=aliases if isinstance(aliases, list) else [],
        category=a.category,
        sublabel=a.sublabel,
        kabupaten_kota=a.kabupaten_kota,
        lat=float(a.lat),
        lon=float(a.lon),
        h3_id=a.h3_id,
        is_verified=bool(a.is_verified),
    )


@router.get("/listings", response_model=list[PropertyListingOut])
def admin_list_listings(
    moderation_status: Optional[ModerationStatusType] = Query(default=None),
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> list[PropertyListingOut]:
    stmt = (
        select(
            PropertyListing,
            User.full_name,
            User.agency_name,
            User.phone,
            func.count(LeadClick.id).label("lead_cnt"),
        )
        .join(User, PropertyListing.agent_id == User.id)
        .outerjoin(LeadClick, LeadClick.listing_id == PropertyListing.id)
        .group_by(PropertyListing.id, User.full_name, User.agency_name, User.phone)
        .order_by(
            func.case((PropertyListing.moderation_status == "pending", 0), else_=1),
            PropertyListing.updated_at.desc(),
        )
    )
    if moderation_status:
        stmt = stmt.where(PropertyListing.moderation_status == moderation_status)

    rows = db.execute(stmt).all()
    return [
        _serialize_listing(l, str(fn or ""), str(an or ""), str(ph or ""), int(cnt or 0))
        for l, fn, an, ph, cnt in rows
    ]


@router.patch("/listings/{listing_id}/moderate", response_model=PropertyListingOut)
def moderate_listing(
    listing_id: str,
    payload: ModerationPayload,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> PropertyListingOut:
    listing = db.get(PropertyListing, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing tidak ditemukan.")
    listing.moderation_status = payload.moderation_status
    listing.moderation_note = payload.moderation_note.strip()
    db.commit()
    db.refresh(listing)

    owner = db.get(User, listing.agent_id)
    lead_cnt = int(db.scalar(select(func.count(LeadClick.id)).where(LeadClick.listing_id == listing.id)) or 0)
    return _serialize_listing(
        listing,
        owner.full_name if owner else "",
        owner.agency_name if owner else "",
        owner.phone if owner else "",
        lead_cnt,
    )


@router.get("/anchors", response_model=list[AnchorLandmarkOut])
def admin_list_anchors(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> list[AnchorLandmarkOut]:
    anchors = list(db.scalars(select(AnchorLandmark).order_by(AnchorLandmark.category, AnchorLandmark.name)).all())
    return [_to_anchor_out(a) for a in anchors]


@router.post("/anchors", response_model=AnchorLandmarkOut, status_code=status.HTTP_201_CREATED)
def admin_create_anchor(
    payload: AnchorLandmarkCreate,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> AnchorLandmarkOut:
    existing = db.scalar(select(AnchorLandmark).where(AnchorLandmark.slug == payload.slug))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Slug anchor sudah digunakan.")

    spatial_service = request.app.state.spatial_service
    spatial_service._ensure_cells_loaded()
    direct_h3 = h3.latlng_to_cell(payload.lat, payload.lon, 9)
    if direct_h3 in spatial_service._cells_by_id:
        valid_h3 = direct_h3
    else:
        nearest = min(
            spatial_service._cells_by_id.values(),
            key=lambda c: haversine_m(payload.lat, payload.lon, float(c["lat"]), float(c["lon"])),
        )
        valid_h3 = str(nearest["h3_id"])

    anchor = AnchorLandmark(
        slug=payload.slug,
        name=payload.name.strip(),
        aliases_json=json.dumps([a.strip() for a in payload.aliases if a.strip()], ensure_ascii=False),
        category=payload.category.strip(),
        sublabel=payload.sublabel.strip(),
        kabupaten_kota=payload.kabupaten_kota.strip(),
        lat=payload.lat,
        lon=payload.lon,
        h3_id=valid_h3,
        is_verified=payload.is_verified,
        created_by_user_id=admin.id,
    )
    db.add(anchor)
    db.commit()
    db.refresh(anchor)
    return _to_anchor_out(anchor)


@router.patch("/anchors/{anchor_id}", response_model=AnchorLandmarkOut)
def admin_update_anchor(
    anchor_id: str,
    payload: AnchorLandmarkUpdate,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> AnchorLandmarkOut:
    anchor = db.get(AnchorLandmark, anchor_id)
    if anchor is None:
        raise HTTPException(status_code=404, detail="Anchor tidak ditemukan.")

    data = payload.model_dump(exclude_unset=True)
    if "aliases" in data and data["aliases"] is not None:
        anchor.aliases_json = json.dumps(
            [str(a).strip() for a in data.pop("aliases") if str(a).strip()],
            ensure_ascii=False,
        )
    for k, v in data.items():
        setattr(anchor, k, v.strip() if isinstance(v, str) else v)

    if "lat" in data or "lon" in data:
        spatial_service = request.app.state.spatial_service
        spatial_service._ensure_cells_loaded()
        direct_h3 = h3.latlng_to_cell(anchor.lat, anchor.lon, 9)
        if direct_h3 in spatial_service._cells_by_id:
            anchor.h3_id = direct_h3
        else:
            nearest = min(
                spatial_service._cells_by_id.values(),
                key=lambda c: haversine_m(anchor.lat, anchor.lon, float(c["lat"]), float(c["lon"])),
            )
            anchor.h3_id = str(nearest["h3_id"])

    db.commit()
    db.refresh(anchor)
    return _to_anchor_out(anchor)


@router.delete("/anchors/{anchor_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def admin_delete_anchor(
    anchor_id: str,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> Response:
    anchor = db.get(AnchorLandmark, anchor_id)
    if anchor is None:
        raise HTTPException(status_code=404, detail="Anchor tidak ditemukan.")
    db.delete(anchor)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/nl-health", response_model=NLHealthResponse)
def admin_nl_health(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> NLHealthResponse:
    rows = db.scalars(select(NLQueryLog)).all()
    total = len(rows)
    if total == 0:
        return NLHealthResponse()
    llm_cnt = sum(1 for r in rows if r.parser_mode == "llm_structured")
    fb_cnt = total - llm_cnt
    rel_cnt = sum(1 for r in rows if r.relaxed)
    avg_ms = round(sum(float(r.latency_ms or 0.0) for r in rows) / total, 2)
    return NLHealthResponse(
        total_queries=total,
        llm_structured_count=llm_cnt,
        deterministic_fallback_count=fb_cnt,
        fallback_rate_pct=round((fb_cnt / total) * 100.0, 2),
        relaxed_count=rel_cnt,
        avg_latency_ms=avg_ms,
    )
