"""Model API endpoints."""

import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.session import get_db
from genapi_registry.schemas.model import ModelListResponse, ModelSummary, ModelWithProvider
from genapi_registry.services.model_service import get_model_by_slugs, list_models

router = APIRouter(prefix="/models", tags=["Models"])


@router.get("", response_model=ModelListResponse)
async def get_models(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=50, ge=1, le=200, description="Items per page"),
    type: str | None = Query(default=None, description="Filter by model type (e.g., text_to_image)"),
    provider_slug: str | None = Query(default=None, description="Filter by provider slug"),
    status: str | None = Query(default=None, description="Filter by status"),
    nsfw_allowed: bool | None = Query(default=None, description="Filter by NSFW capability"),
    has_reference_image: bool | None = Query(default=None, description="Filter by reference image support"),
    has_negative_prompt: bool | None = Query(default=None, description="Filter by negative prompt support"),
    has_controlnet: bool | None = Query(default=None, description="Filter by ControlNet support"),
    has_seed: bool | None = Query(default=None, description="Filter by seed support"),
    async_mode: bool | None = Query(default=None, description="Filter by async/sync mode"),
    output_format: str | None = Query(default=None, description="Filter by output format (e.g., png, mp4)"),
    sort_by: str = Query(default="name", description="Sort field"),
    db: AsyncSession = Depends(get_db),
):
    """List all models across providers with powerful filtering."""
    models, total = await list_models(
        session=db,
        page=page,
        page_size=page_size,
        model_type=type,
        provider_slug=provider_slug,
        status=status,
        nsfw_allowed=nsfw_allowed,
        has_reference_image=has_reference_image,
        has_negative_prompt=has_negative_prompt,
        has_controlnet=has_controlnet,
        has_seed=has_seed,
        async_mode=async_mode,
        output_format=output_format,
        sort_by=sort_by,
    )

    items = [ModelSummary(**m) for m in models]

    return ModelListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0,
    )


@router.get("/{provider_slug}/{model_slug}", response_model=ModelWithProvider)
async def get_model(
    provider_slug: str,
    model_slug: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single model by provider and model slug."""
    model = await get_model_by_slugs(db, provider_slug, model_slug)
    if model is None:
        raise HTTPException(
            status_code=404,
            detail=f"Model '{model_slug}' not found for provider '{provider_slug}'",
        )
    return ModelWithProvider(**model)
