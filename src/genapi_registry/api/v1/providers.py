"""Provider API endpoints."""

import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.session import get_db
from genapi_registry.schemas.provider import ProviderDetail, ProviderListResponse, ProviderSummary
from genapi_registry.services.provider_service import get_provider_by_slug, list_providers

router = APIRouter(prefix="/providers", tags=["Providers"])


@router.get("", response_model=ProviderListResponse)
async def get_providers(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=50, ge=1, le=200, description="Items per page"),
    category: str | None = Query(default=None, description="Filter by category"),
    status: str | None = Query(default=None, description="Filter by status"),
    pricing_model: str | None = Query(default=None, description="Filter by pricing model"),
    has_free_tier: bool | None = Query(default=None, description="Filter by free tier availability"),
    sort_by: str = Query(default="name", description="Sort field"),
    db: AsyncSession = Depends(get_db),
):
    """List all providers with optional filtering and pagination."""
    providers, total = await list_providers(
        session=db,
        page=page,
        page_size=page_size,
        category=category,
        status=status,
        pricing_model=pricing_model,
        has_free_tier=has_free_tier,
        sort_by=sort_by,
    )

    items = [
        ProviderSummary(
            id=p.id,
            slug=p.slug,
            name=p.name,
            description=p.description,
            website=p.website,
            status=p.status,
            category=p.category,
            pricing_model=p.pricing_model,
            free_tier=p.free_tier,
            models_count=len(p.models),
            social=p.social,
        )
        for p in providers
    ]

    return ProviderListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0,
    )


@router.get("/{slug}", response_model=ProviderDetail)
async def get_provider(
    slug: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single provider by slug with all model details."""
    provider = await get_provider_by_slug(db, slug)
    if provider is None:
        raise HTTPException(status_code=404, detail=f"Provider '{slug}' not found")
    return ProviderDetail.model_validate(provider)
