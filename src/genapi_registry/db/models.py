"""SQLAlchemy ORM models for the GenAPI Registry."""

from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Index, Integer, String, Text, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, GUID, TimestampMixin, UUIDPrimaryKeyMixin


class Provider(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An AI API provider (e.g., OpenAI, Replicate, fal.ai)."""

    __tablename__ = "providers"

    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    website: Mapped[str] = mapped_column(String(512), nullable=False)
    docs_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    api_base_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    auth_method: Mapped[str] = mapped_column(String(32), nullable=False, default="api_key")
    pricing_model: Mapped[str | None] = mapped_column(String(32), nullable=True)

    # JSON columns for variable-structure data
    # Uses native JSONB on PostgreSQL, JSON on other backends (e.g., SQLite for tests)
    social: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    free_tier: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Change detection
    yaml_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Relationships
    models: Mapped[list["Model"]] = relationship(
        "Model",
        back_populates="provider",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Provider slug={self.slug!r} name={self.name!r}>"


class Model(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A specific model/endpoint offered by a provider."""

    __tablename__ = "models"

    provider_id: Mapped[str] = mapped_column(
        GUID(), ForeignKey("providers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    slug: Mapped[str] = mapped_column(String(128), nullable=False)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    model_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    types: Mapped[list | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    endpoint: Mapped[str | None] = mapped_column(String(512), nullable=True)
    method: Mapped[str] = mapped_column(String(8), nullable=False, default="POST")
    async_mode: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # JSON columns for nested structures
    input: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    output: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    content_policy: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    pricing: Mapped[list | None] = mapped_column(JSON, nullable=True)
    rate_limits: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    average_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_updated: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Aggregator model tracking
    upstream_provider: Mapped[str | None] = mapped_column(String(64), nullable=True)
    upstream_model_id: Mapped[str | None] = mapped_column(String(256), nullable=True)

    # Relationships
    provider: Mapped["Provider"] = relationship("Provider", back_populates="models")

    __table_args__ = (
        UniqueConstraint("provider_id", "slug", name="uq_model_provider_slug"),
        # GIN indexes for fast JSONB queries on PostgreSQL
        # These are PostgreSQL-specific and will be included in Alembic migrations
        # Index("ix_model_input_gin", "input", postgresql_using="gin"),
        # Index("ix_model_output_gin", "output", postgresql_using="gin"),
    )

    def __repr__(self) -> str:
        return f"<Model slug={self.slug!r} type={self.type!r}>"
