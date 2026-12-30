"""Public listing browsing, area market summary, lead clicks, and agent listing CRUD."""

from __future__ import annotations

import statistics
from typing import Optional

import h3
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth import get_optional_user, require_roles
from backend.db import get_db
from backend.models import LeadClick, PropertyListing, User
from backend.schemas import (
    AreaMarketSummary,
    LeadClickRequest,
    LeadClickResponse,
    PropertyListingCreate,
    PropertyListingOut,
    PropertyListingUpdate,
    PropertyType,
    TransactionType,
)
from backend.services.spatial import haversine_m

router = APIRouter(prefix="/api/v1", tags=["listings"])


def _serialize_listing(
    listing: PropertyListing,
    agent_name: str,
    agency_name: str,
    agent_phone: str,
    lead_clicks_count: int,
    *,
    distance_km: Optional[float] = None,
    flood_risk_level: Optional[str] = None,
) -> PropertyListingOut:
    return PropertyListingOut(
        id=listing.id,
        agent_id=listing.agent_id,
        agent_name=agent_name,
        agency_name=agency_name,
        agent_phone=agent_phone,
        title=listing.title,
        property_type=listing.property_type,  # type: ignore[arg-type]
        transaction_type=listing.transaction_type,  # type: ignore[arg-type]
        price_idr=int(listing.price_idr),
        price_period=listing.price_period,  # type: ignore[arg-type]
        land_area_m2=float(listing.land_area_m2),
        building_area_m2=float(listing.building_area_m2),
        bedrooms=int(listing.bedrooms),
        bathrooms=int(listing.bathrooms),
        address_hint=listing.address_hint,
        kabupaten_kota=listing.kabupaten_kota,
        kecamatan_name=listing.kecamatan_name,
        kelurahan_name=listing.kelurahan_name,
        lat=float(listing.lat),
        lon=float(listing.lon),
        h3_id=listing.h3_id,
        description=listing.description,
        contact_url=listing.contact_url,
        availability_status=listing.availability_status,  # type: ignore[arg-type]
        moderation_status=listing.moderation_status,  # type: ignore[arg-type]
        moderation_note=listing.moderation_note,
        is_dummy=bool(listing.is_dummy),
        lead_clicks_count=lead_clicks_count,
        distance_km=distance_km,
        flood_risk_level=flood_risk_level,  # type: ignore[arg-type]
    )


def _resolve_h3_for_coords(lat: float, lon: float, spatial_service) -> str:
    spatial_service._ensure_cells_loaded()
    direct = h3.latlng_to_cell(lat, lon, 9)
    if direct in spatial_service._cells_by_id:
        return direct
    nearest = min(
        spatial_service._cells_by_id.values(),
        key=lambda c: haversine_m(lat, lon, float(c["lat"]), float(c["lon"])),
    )
    return str(nearest["h3_id"])


@router.get("/listings", response_model=list[PropertyListingOut])
def list_public_listings(
    request: Request,
    h3_id: Optional[str] = Query(default=None),
    property_type: Optional[PropertyType] = Query(default=None),
    transaction_type: Optional[TransactionType] = Query(default=None),
    kabupaten_kota: Optional[str] = Query(default=None),
    min_area: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[int] = Query(default=None, gt=0),
    only_available: bool = Query(default=True),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=150, ge=1, le=300),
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
        .where(PropertyListing.moderation_status == "approved")
        .group_by(PropertyListing.id, User.full_name, User.agency_name, User.phone)
        .order_by(PropertyListing.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    if only_available:
        stmt = stmt.where(PropertyListing.availability_status == "tersedia")
    if h3_id:
        stmt = stmt.where(PropertyListing.h3_id == h3_id)
    if property_type:
        stmt = stmt.where(PropertyListing.property_type == property_type)
    if transaction_type:
        stmt = stmt.where(PropertyListing.transaction_type == transaction_type)
    if kabupaten_kota:
        stmt = stmt.where(PropertyListing.kabupaten_kota == kabupaten_kota)
    if min_area is not None:
        stmt = stmt.where(PropertyListing.land_area_m2 >= min_area)
    if max_price is not None:
        stmt = stmt.where(PropertyListing.price_idr <= max_price)

    spatial_service = request.app.state.spatial_service
    spatial_service._ensure_cells_loaded()
    rows = db.execute(stmt).all()
    return [
        _serialize_listing(
            l,
            str(fn or ""),
            str(an or ""),
            str(ph or ""),
            int(cnt or 0),
            flood_risk_level=str(spatial_service._cells_by_id.get(l.h3_id, {}).get("flood_risk_level") or "rendah"),
        )
        for l, fn, an, ph, cnt in rows
    ]


@router.get("/listings/area-summary/{h3_id}", response_model=AreaMarketSummary)
def area_market_summary(
    h3_id: str,
    request: Request,
    radius_km: float = Query(default=1.5, ge=0.5, le=5.0),
    db: Session = Depends(get_db),
) -> AreaMarketSummary:
    spatial_service = request.app.state.spatial_service
    spatial_service._ensure_cells_loaded()
    cell = spatial_service._cells_by_id.get(h3_id)
    if cell is None:
        raise HTTPException(status_code=404, detail=f"H3 cell '{h3_id}' tidak ditemukan.")

    clat, clon = float(cell["lat"]), float(cell["lon"])
    rows = db.execute(
        select(
            PropertyListing,
            User.full_name,
            User.agency_name,
            User.phone,
            func.count(LeadClick.id).label("lead_cnt"),
        )
        .join(User, PropertyListing.agent_id == User.id)
        .outerjoin(LeadClick, LeadClick.listing_id == PropertyListing.id)
        .where(
            PropertyListing.moderation_status == "approved",
            PropertyListing.availability_status == "tersedia",
        )
        .group_by(PropertyListing.id, User.full_name, User.agency_name, User.phone)
    ).all()

    nearby: list[tuple[float, PropertyListingOut]] = []
    sale_prices: list[int] = []
    rent_year_prices: list[int] = []
    rent_month_prices: list[int] = []
    price_per_m2: list[int] = []

    for l, fn, an, ph, cnt in rows:
        d_km = haversine_m(clat, clon, l.lat, l.lon) / 1000.0
        if d_km > radius_km:
            continue
        if l.transaction_type == "jual":
            sale_prices.append(int(l.price_idr))
            if l.land_area_m2 > 0:
                price_per_m2.append(int(round(l.price_idr / l.land_area_m2)))
        elif l.price_period == "bulan":
            rent_month_prices.append(int(l.price_idr))
        else:
            rent_year_prices.append(int(l.price_idr))

        out = _serialize_listing(
            l,
            str(fn or ""),
            str(an or ""),
            str(ph or ""),
            int(cnt or 0),
            distance_km=round(d_km, 2),
            flood_risk_level=str(spatial_service._cells_by_id.get(l.h3_id, {}).get("flood_risk_level") or "rendah"),
        )
        nearby.append((d_km, out))

    nearby.sort(key=lambda item: item[0])

    return AreaMarketSummary(
        h3_id=h3_id,
        radius_km=radius_km,
        active_count=len(nearby),
        sale_count=len(sale_prices),
        rent_count=len(rent_year_prices) + len(rent_month_prices),
        median_sale_price_idr=int(statistics.median(sale_prices)) if sale_prices else None,
        median_rent_year_idr=int(statistics.median(rent_year_prices)) if rent_year_prices else None,
        median_rent_month_idr=int(statistics.median(rent_month_prices)) if rent_month_prices else None,
        median_price_per_m2_idr=int(statistics.median(price_per_m2)) if price_per_m2 else None,
        listings=[item[1] for item in nearby[:12]],
    )


@router.post("/listings/{listing_id}/lead-click", response_model=LeadClickResponse)
def track_lead_click(
    listing_id: str,
    payload: LeadClickRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> LeadClickResponse:
    listing = db.get(PropertyListing, listing_id)
    if listing is None or listing.moderation_status != "approved":
        raise HTTPException(status_code=404, detail="Listing tidak ditemukan.")

    db.add(
        LeadClick(
            listing_id=listing.id,
            user_id=user.id if user else None,
            source=payload.source or "inspector",
        )
    )
    db.commit()

    total_clicks = int(
        db.scalar(select(func.count(LeadClick.id)).where(LeadClick.listing_id == listing.id)) or 0
    )
    contact_url = listing.contact_url or f"https://wa.me/6281227101001?text=Halo%20TerasSolo"
    return LeadClickResponse(listing_id=listing.id, contact_url=contact_url, total_clicks=total_clicks)


# ---------------------------------------------------------------------------
# Agent-scoped listing management (strict ownership or admin)
# ---------------------------------------------------------------------------

@router.get("/agent/listings", response_model=list[PropertyListingOut])
def list_agent_listings(
    user: User = Depends(require_roles("agent", "admin")),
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
        .order_by(PropertyListing.updated_at.desc())
    )
    if user.role != "admin":
        stmt = stmt.where(PropertyListing.agent_id == user.id)

    rows = db.execute(stmt).all()
    return [
        _serialize_listing(l, str(fn or ""), str(an or ""), str(ph or ""), int(cnt or 0))
        for l, fn, an, ph, cnt in rows
    ]


@router.post("/agent/listings", response_model=PropertyListingOut, status_code=status.HTTP_201_CREATED)
def create_agent_listing(
    payload: PropertyListingCreate,
    request: Request,
    user: User = Depends(require_roles("agent", "admin")),
    db: Session = Depends(get_db),
) -> PropertyListingOut:
    spatial_service = request.app.state.spatial_service
    resolved_h3 = _resolve_h3_for_coords(payload.lat, payload.lon, spatial_service)
    cell = spatial_service._cells_by_id.get(resolved_h3, {})

    listing = PropertyListing(
        agent_id=user.id,
        title=payload.title.strip(),
        property_type=payload.property_type,
        transaction_type=payload.transaction_type,
        price_idr=payload.price_idr,
        price_period=payload.price_period,
        land_area_m2=payload.land_area_m2,
        building_area_m2=payload.building_area_m2,
        bedrooms=payload.bedrooms,
        bathrooms=payload.bathrooms,
        address_hint=payload.address_hint.strip(),
        kabupaten_kota=payload.kabupaten_kota or str(cell.get("kabupaten_kota") or "Kota Surakarta"),
        kecamatan_name=payload.kecamatan_name or str(cell.get("kecamatan_name") or ""),
        kelurahan_name=payload.kelurahan_name or str(cell.get("kelurahan_name") or ""),
        lat=payload.lat,
        lon=payload.lon,
        h3_id=resolved_h3,
        description=payload.description.strip(),
        contact_url=payload.contact_url.strip() or f"https://wa.me/{(user.phone or '6281227101001').lstrip('0')}",
        availability_status=payload.availability_status,
        moderation_status="approved" if user.role == "admin" else "pending",
        moderation_note="Disetujui otomatis (admin)" if user.role == "admin" else "Menunggu moderasi admin",
        is_dummy=False,
    )
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return _serialize_listing(listing, user.full_name, user.agency_name, user.phone, 0)


@router.patch("/agent/listings/{listing_id}", response_model=PropertyListingOut)
def update_agent_listing(
    listing_id: str,
    payload: PropertyListingUpdate,
    request: Request,
    user: User = Depends(require_roles("agent", "admin")),
    db: Session = Depends(get_db),
) -> PropertyListingOut:
    listing = db.get(PropertyListing, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing tidak ditemukan.")
    if user.role != "admin" and listing.agent_id != user.id:
        raise HTTPException(status_code=403, detail="Anda tidak memiliki akses mengubah listing agen lain.")

    substantive_fields = {
        "title",
        "property_type",
        "transaction_type",
        "price_idr",
        "price_period",
        "land_area_m2",
        "building_area_m2",
        "address_hint",
        "lat",
        "lon",
        "description",
    }
    was_approved = listing.moderation_status == "approved"
    was_rejected = listing.moderation_status == "rejected"

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(listing, k, v)

    if "lat" in data or "lon" in data:
        spatial_service = request.app.state.spatial_service
        listing.h3_id = _resolve_h3_for_coords(listing.lat, listing.lon, spatial_service)

    if user.role != "admin" and any(k in data for k in substantive_fields):
        if was_approved or was_rejected:
            listing.moderation_status = "pending"
            listing.moderation_note = "Diperbarui agen; menunggu moderasi ulang admin"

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


@router.delete("/agent/listings/{listing_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_agent_listing(
    listing_id: str,
    user: User = Depends(require_roles("agent", "admin")),
    db: Session = Depends(get_db),
) -> Response:
    listing = db.get(PropertyListing, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing tidak ditemukan.")
    if user.role != "admin" and listing.agent_id != user.id:
        raise HTTPException(status_code=403, detail="Anda tidak memiliki akses menghapus listing agen lain.")
    db.delete(listing)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
