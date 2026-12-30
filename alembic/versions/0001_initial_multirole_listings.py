"""Initial multi-role users, verified anchors, listings, and lead clicks schema.

Revision ID: 0001_initial_multirole_listings
Revises:
Create Date: 2026-12-29 15:30:00

"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_multirole_listings"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    if "users" not in existing:
        op.create_table(
            "users",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("email", sa.String(length=320), nullable=False),
            sa.Column("full_name", sa.String(length=200), nullable=False, server_default=""),
            sa.Column("password_hash", sa.String(length=512), nullable=False),
            sa.Column("role", sa.String(length=20), nullable=False, server_default="user"),
            sa.Column("phone", sa.String(length=64), nullable=False, server_default=""),
            sa.Column("agency_name", sa.String(length=160), nullable=False, server_default=""),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("token_version", sa.Integer(), nullable=False, server_default=sa.text("1")),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.CheckConstraint("role IN ('user', 'agent', 'admin')", name="ck_users_role"),
        )
        op.create_index("ix_users_email", "users", ["email"], unique=True)
        op.create_index("ix_users_role", "users", ["role"], unique=False)

    if "anchor_landmarks" not in existing:
        op.create_table(
            "anchor_landmarks",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("slug", sa.String(length=100), nullable=False),
            sa.Column("name", sa.String(length=200), nullable=False),
            sa.Column("aliases_json", sa.Text(), nullable=False, server_default="[]"),
            sa.Column("category", sa.String(length=64), nullable=False, server_default="Kawasan"),
            sa.Column("sublabel", sa.String(length=200), nullable=False, server_default=""),
            sa.Column("kabupaten_kota", sa.String(length=100), nullable=False, server_default="Kota Surakarta"),
            sa.Column("lat", sa.Float(), nullable=False),
            sa.Column("lon", sa.Float(), nullable=False),
            sa.Column("h3_id", sa.String(length=32), nullable=False),
            sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("created_by_user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_anchor_landmarks_slug", "anchor_landmarks", ["slug"], unique=True)
        op.create_index("ix_anchor_landmarks_name", "anchor_landmarks", ["name"], unique=False)
        op.create_index("ix_anchor_landmarks_h3_id", "anchor_landmarks", ["h3_id"], unique=False)

    if "property_listings" not in existing:
        op.create_table(
            "property_listings",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("agent_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("title", sa.String(length=220), nullable=False),
            sa.Column("property_type", sa.String(length=24), nullable=False),
            sa.Column("transaction_type", sa.String(length=16), nullable=False),
            sa.Column("price_idr", sa.BigInteger(), nullable=False),
            sa.Column("price_period", sa.String(length=16), nullable=False, server_default="total"),
            sa.Column("land_area_m2", sa.Float(), nullable=False),
            sa.Column("building_area_m2", sa.Float(), nullable=False, server_default=sa.text("0")),
            sa.Column("bedrooms", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("bathrooms", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("address_hint", sa.String(length=255), nullable=False, server_default=""),
            sa.Column("kabupaten_kota", sa.String(length=100), nullable=False),
            sa.Column("kecamatan_name", sa.String(length=100), nullable=False, server_default=""),
            sa.Column("kelurahan_name", sa.String(length=100), nullable=False, server_default=""),
            sa.Column("lat", sa.Float(), nullable=False),
            sa.Column("lon", sa.Float(), nullable=False),
            sa.Column("h3_id", sa.String(length=32), nullable=False),
            sa.Column("description", sa.Text(), nullable=False, server_default=""),
            sa.Column("contact_url", sa.String(length=500), nullable=False, server_default=""),
            sa.Column("availability_status", sa.String(length=24), nullable=False, server_default="tersedia"),
            sa.Column("moderation_status", sa.String(length=24), nullable=False, server_default="pending"),
            sa.Column("moderation_note", sa.Text(), nullable=False, server_default=""),
            sa.Column("is_dummy", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.CheckConstraint("property_type IN ('rumah', 'kontrakan', 'tanah', 'kos')", name="ck_listings_property_type"),
            sa.CheckConstraint("transaction_type IN ('jual', 'sewa')", name="ck_listings_transaction_type"),
            sa.CheckConstraint("price_period IN ('total', 'tahun', 'bulan')", name="ck_listings_price_period"),
            sa.CheckConstraint("availability_status IN ('tersedia', 'terjual', 'tersewa')", name="ck_listings_availability_status"),
            sa.CheckConstraint("moderation_status IN ('approved', 'pending', 'rejected')", name="ck_listings_moderation_status"),
        )
        for col in ("agent_id", "property_type", "transaction_type", "price_idr", "land_area_m2", "kabupaten_kota", "h3_id", "availability_status", "moderation_status"):
            op.create_index(f"ix_property_listings_{col}", "property_listings", [col], unique=False)

    if "lead_clicks" not in existing:
        op.create_table(
            "lead_clicks",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("listing_id", sa.String(length=36), sa.ForeignKey("property_listings.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("source", sa.String(length=48), nullable=False, server_default="inspector"),
            sa.Column("clicked_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_lead_clicks_listing_id", "lead_clicks", ["listing_id"], unique=False)
        op.create_index("ix_lead_clicks_user_id", "lead_clicks", ["user_id"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    for tbl in ("lead_clicks", "property_listings", "anchor_landmarks", "users"):
        if tbl in existing:
            op.drop_table(tbl)
