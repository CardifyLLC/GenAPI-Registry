"""Pydantic schemas for provider responses."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from .common import PaginatedResponse
from .model import ModelSummary, ModelDetail


class ProviderSummary(BaseModel):
    """Provider summary (used in list views)."""

    id: UUID
    slug: str
    name: str
    description: str
    website: str
    status: str
    category: str
    pricing_model: str | None
    free_tier: dict | None
    models_count: int = Field(default=0, description="Number of models offered")
    social: dict | None = None

    model_config = {"from_attributes": True}


class ProviderDetail(BaseModel):
    """Full provider detail including all models."""

    id: UUID
    slug: str
    name: str
    description: str
    website: str
    docs_url: str | None
    api_base_url: str | None
    status: str
    category: str
    auth_method: str
    pricing_model: str | None
    social: dict | None
    free_tier: dict | None
    meta: dict | None
    models: list[ModelDetail] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProviderListResponse(PaginatedResponse):
    """Paginated list of providers."""

    items: list[ProviderSummary]
