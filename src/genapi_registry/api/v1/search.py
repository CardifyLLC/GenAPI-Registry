"""Search API endpoint."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.session import get_db
from genapi_registry.schemas.model import ModelSummary
from genapi_registry.schemas.provider import ProviderSummary
from genapi_registry.schemas.search import SearchResult
from genapi_registry.services.search_service import search

router = APIRouter(tags=["Search"])


@router.get("/search", response_model=SearchResult)
async def search_registry(
    q: str = Query(min_length=1, max_length=200, description="Search query"),
    limit: int = Query(default=20, ge=1, le=100, description="Max results per category"),
    db: AsyncSession = Depends(get_db),
):
    """Search across providers and models by name, description, or slug."""
    results = await search(db, query=q, limit=limit)

    return SearchResult(
        providers=[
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
                models_count=len(p.models) if hasattr(p, "models") else 0,
            )
            for p in results["providers"]
        ],
        models=[ModelSummary(**m) for m in results["models"]],
        total_providers=results["total_providers"],
        total_models=results["total_models"],
    )
