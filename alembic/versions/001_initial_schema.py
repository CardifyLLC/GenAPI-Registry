"""Initial schema - providers and models tables.

Revision ID: 001
Revises:
Create Date: 2026-03-15
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

# revision identifiers, used by Alembic.
revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create providers table
    op.create_table(
        "providers",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("slug", sa.String(64), nullable=False, unique=True, index=True),
        sa.Column("name", sa.String(128), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("website", sa.String(512), nullable=False),
        sa.Column("docs_url", sa.String(512), nullable=True),
        sa.Column("api_base_url", sa.String(512), nullable=True),
        sa.Column("status", sa.String(32), nullable=False, index=True),
        sa.Column("category", sa.String(32), nullable=False, index=True),
        sa.Column("auth_method", sa.String(32), nullable=False, server_default="api_key"),
        sa.Column("pricing_model", sa.String(32), nullable=True),
        sa.Column("social", JSONB(), nullable=True),
        sa.Column("free_tier", JSONB(), nullable=True),
        sa.Column("meta", JSONB(), nullable=True),
        sa.Column("yaml_hash", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # Create models table
    op.create_table(
        "models",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "provider_id",
            UUID(as_uuid=True),
            sa.ForeignKey("providers.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("model_id", sa.String(256), nullable=True),
        sa.Column("type", sa.String(32), nullable=False, index=True),
        sa.Column("types", JSONB(), nullable=True),
        sa.Column("status", sa.String(32), nullable=False, index=True),
        sa.Column("endpoint", sa.String(512), nullable=True),
        sa.Column("method", sa.String(8), nullable=False, server_default="POST"),
        sa.Column("async_mode", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("input", JSONB(), nullable=True),
        sa.Column("output", JSONB(), nullable=True),
        sa.Column("content_policy", JSONB(), nullable=True),
        sa.Column("pricing", JSONB(), nullable=True),
        sa.Column("rate_limits", JSONB(), nullable=True),
        sa.Column("average_latency_ms", sa.Integer(), nullable=True),
        sa.Column("last_updated", sa.Date(), nullable=True),
        sa.Column("upstream_provider", sa.String(64), nullable=True),
        sa.Column("upstream_model_id", sa.String(256), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("provider_id", "slug", name="uq_model_provider_slug"),
    )

    # Create GIN indexes for JSONB columns (PostgreSQL-specific, enable fast contains/exists)
    op.create_index("ix_model_input_gin", "models", ["input"], postgresql_using="gin")
    op.create_index("ix_model_output_gin", "models", ["output"], postgresql_using="gin")


def downgrade() -> None:
    op.drop_index("ix_model_output_gin", table_name="models")
    op.drop_index("ix_model_input_gin", table_name="models")
    op.drop_table("models")
    op.drop_table("providers")
