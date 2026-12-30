"""Add nl_query_logs, saved_comparisons, and composite listing index.

Revision ID: 0002_nl_logs_saved_comparisons
Revises: 0001_initial_multirole_listings
Create Date: 2026-12-30
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0002_nl_logs_saved_comparisons"
down_revision = "0001_initial_multirole_listings"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "nl_query_logs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("query_text", sa.String(length=400), nullable=False),
        sa.Column("parser_mode", sa.String(length=32), nullable=False),
        sa.Column("exact_match_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("relaxed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("returned_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("latency_ms", sa.Float(), nullable=False, server_default=sa.text("0")),
        sa.Column("unresolved_anchors_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_nl_query_logs_user_id", "nl_query_logs", ["user_id"])
    op.create_index("ix_nl_query_logs_parser_mode", "nl_query_logs", ["parser_mode"])
    op.create_index("ix_nl_query_logs_created_at", "nl_query_logs", ["created_at"])

    op.create_table(
        "saved_comparisons",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("label", sa.String(length=160), nullable=False, server_default="Perbandingan Zona"),
        sa.Column("profile", sa.String(length=32), nullable=False, server_default="keluarga_muda"),
        sa.Column("h3_ids_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("anchors_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_saved_comparisons_user_id", "saved_comparisons", ["user_id"])
    op.create_index("ix_saved_comparisons_created_at", "saved_comparisons", ["created_at"])

    op.create_index(
        "ix_listings_h3_mod_avail",
        "property_listings",
        ["h3_id", "moderation_status", "availability_status"],
    )


def downgrade() -> None:
    op.drop_index("ix_listings_h3_mod_avail", table_name="property_listings")
    op.drop_table("saved_comparisons")
    op.drop_table("nl_query_logs")
