"""Pydantic schemas for model responses."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

from .common import PaginatedResponse


class ModelSummary(BaseModel):
    """Model summary (used in list views)."""

    id: UUID
    slug: str
    name: str
    type: str
    status: str
    provider_slug: str
    provider_name: str
    async_mode: bool = False
    content_policy: dict | None = None
    pricing: list | None = None
    average_latency_ms: int | None = None

    model_config = {"from_attributes": True}


class ModelDetail(BaseModel):
    """Full model detail."""

    id: UUID
    slug: str
    name: str
    model_id: str | None
    type: str
    types: list | None
    status: str
    endpoint: str | None
    method: str
    async_mode: bool
    input: dict | None
    output: dict | None
    content_policy: dict | None
    pricing: list | None
    rate_limits: dict | None
    average_latency_ms: int | None
    last_updated: date | None
    upstream_provider: str | None
    upstream_model_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ModelWithProvider(ModelDetail):
    """Model detail with provider info included."""

    provider_slug: str
    provider_name: str
    provider_category: str


class ModelListResponse(PaginatedResponse):
    """Paginated list of models."""

    items: list[ModelSummary]
