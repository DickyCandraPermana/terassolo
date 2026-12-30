"""SQLAlchemy ORM models for TerasSolo multi-role transactional DB."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

import sqlalchemy as sa
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    """Multi-role user account supporting user, agent, and admin."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'agent', 'admin')", name="ck_users_role"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False, default="", server_default="")
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="user", server_default="user", index=True)
    phone: Mapped[str] = mapped_column(String(64), nullable=False, default="", server_default="")
    agency_name: Mapped[str] = mapped_column(String(160), nullable=False, default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=sa.true())
    token_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default=text("1"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow)

    listings: Mapped[list["PropertyListing"]] = relationship(
        back_populates="agent",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class AnchorLandmark(Base):
    """Curated, verified anchor landmarks for Solo Raya to eliminate geocoding noise."""

    __tablename__ = "anchor_landmarks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    aliases_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]", server_default="[]")
    category: Mapped[str] = mapped_column(String(64), nullable=False, default="Kawasan")
    sublabel: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    kabupaten_kota: Mapped[str] = mapped_column(String(100), nullable=False, default="Kota Surakarta")
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    h3_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=sa.true())
    created_by_user_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )


class PropertyListing(Base):
    """Dummy or agent-managed property listing linked to an H3 cell."""

    __tablename__ = "property_listings"
    __table_args__ = (
        CheckConstraint(
            "property_type IN ('rumah', 'kontrakan', 'tanah', 'kos')",
            name="ck_listings_property_type",
        ),
        CheckConstraint(
            "transaction_type IN ('jual', 'sewa')",
            name="ck_listings_transaction_type",
        ),
        CheckConstraint(
            "price_period IN ('total', 'tahun', 'bulan')",
            name="ck_listings_price_period",
        ),
        CheckConstraint(
            "availability_status IN ('tersedia', 'terjual', 'tersewa')",
            name="ck_listings_availability_status",
        ),
        CheckConstraint(
            "moderation_status IN ('approved', 'pending', 'rejected')",
            name="ck_listings_moderation_status",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    agent_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    property_type: Mapped[str] = mapped_column(String(24), nullable=False, index=True)
    transaction_type: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    price_idr: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    price_period: Mapped[str] = mapped_column(String(16), nullable=False, default="total", server_default="total")
    land_area_m2: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    building_area_m2: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, server_default="0")
    bedrooms: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    bathrooms: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    address_hint: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    kabupaten_kota: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    kecamatan_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    kelurahan_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    h3_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    contact_url: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    availability_status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="tersedia", server_default="tersedia", index=True
    )
    moderation_status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="pending", server_default="pending", index=True
    )
    moderation_note: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
    is_dummy: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=sa.true())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    agent: Mapped["User"] = relationship(back_populates="listings")
    lead_clicks: Mapped[list["LeadClick"]] = relationship(
        back_populates="listing",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class LeadClick(Base):
    """Click tracking log when users click contact-agent links."""

    __tablename__ = "lead_clicks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    listing_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("property_listings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    source: Mapped[str] = mapped_column(String(48), nullable=False, default="inspector", server_default="inspector")
    clicked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow)

    listing: Mapped["PropertyListing"] = relationship(back_populates="lead_clicks")


class NLQueryLog(Base):
    """Audit & observability log for Natural Language spatial queries (ENT-PG-05)."""

    __tablename__ = "nl_query_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    query_text: Mapped[str] = mapped_column(String(400), nullable=False)
    parser_mode: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    exact_match_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    relaxed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=sa.false())
    returned_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    latency_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, server_default=text("0"))
    unresolved_anchors_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]", server_default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow, index=True)


class SavedComparison(Base):
    """User-saved comparison sets of 1-3 H3 residential zones (ENT-PG-06)."""

    __tablename__ = "saved_comparisons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    label: Mapped[str] = mapped_column(String(160), nullable=False, default="Perbandingan Zona")
    profile: Mapped[str] = mapped_column(String(32), nullable=False, default="keluarga_muda")
    h3_ids_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    anchors_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utcnow, index=True)
