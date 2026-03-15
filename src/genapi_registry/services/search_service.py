"""Search service for full-text search across providers and models."""

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.models import Model, Provider


async def search(
    session: AsyncSession,
    query: str,
    limit: int = 20,
) -> dict:
    """Search providers and models by text query.

    Searches across provider name, description, and model names.

    Returns:
        Dict with 'providers', 'models', 'total_providers', 'total_models'.
    """
    search_term = f"%{query.lower()}%"

    # Search providers
    provider_query = (
        select(Provider)
        .where(
            or_(
                func.lower(Provider.name).like(search_term),
                func.lower(Provider.description).like(search_term),
                func.lower(Provider.slug).like(search_term),
            )
        )
        .order_by(Provider.name)
        .limit(limit)
    )
    provider_result = await session.execute(provider_query)
    providers = list(provider_result.scalars().unique().all())

    # Search models (with provider info)
    model_query = (
        select(Model, Provider.slug, Provider.name.label("provider_name"))
        .join(Provider)
        .where(
            or_(
                func.lower(Model.name).like(search_term),
                func.lower(Model.slug).like(search_term),
                func.lower(Model.model_id).like(search_term),
            )
        )
        .order_by(Model.name)
        .limit(limit)
    )
    model_result = await session.execute(model_query)
    model_rows = model_result.all()

    models = []
    for model, prov_slug, prov_name in model_rows:
        models.append(
            {
                "id": model.id,
                "slug": model.slug,
                "name": model.name,
                "type": model.type,
                "status": model.status,
                "provider_slug": prov_slug,
                "provider_name": prov_name,
                "async_mode": model.async_mode,
                "content_policy": model.content_policy,
                "pricing": model.pricing,
                "average_latency_ms": model.average_latency_ms,
            }
        )

    return {
        "providers": providers,
        "models": models,
        "total_providers": len(providers),
        "total_models": len(models),
    }
