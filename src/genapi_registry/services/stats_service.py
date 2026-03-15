"""Stats service for aggregate information."""

from sqlalchemy import String, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.models import Model, Provider


async def get_stats(session: AsyncSession) -> dict:
    """Get aggregate statistics about the registry.

    Returns:
        Dict with various aggregate counts and breakdowns.
    """
    # Total counts
    total_providers = (await session.execute(select(func.count(Provider.id)))).scalar_one()
    total_models = (await session.execute(select(func.count(Model.id)))).scalar_one()

    # Providers by category
    cat_query = select(Provider.category, func.count(Provider.id)).group_by(Provider.category)
    cat_result = await session.execute(cat_query)
    providers_by_category = {row[0]: row[1] for row in cat_result.all()}

    # Providers by status
    status_query = select(Provider.status, func.count(Provider.id)).group_by(Provider.status)
    status_result = await session.execute(status_query)
    providers_by_status = {row[0]: row[1] for row in status_result.all()}

    # Models by type
    type_query = select(Model.type, func.count(Model.id)).group_by(Model.type).order_by(func.count(Model.id).desc())
    type_result = await session.execute(type_query)
    models_by_type = {row[0]: row[1] for row in type_result.all()}

    # Models by status
    model_status_query = select(Model.status, func.count(Model.id)).group_by(Model.status)
    model_status_result = await session.execute(model_status_query)
    models_by_status = {row[0]: row[1] for row in model_status_result.all()}

    # NSFW-capable models count (cross-DB compatible)
    nsfw_query = select(func.count(Model.id)).where(
        cast(Model.content_policy["nsfw_allowed"], String).in_(["true", "True"])
    )
    nsfw_count = (await session.execute(nsfw_query)).scalar_one()

    return {
        "total_providers": total_providers,
        "total_models": total_models,
        "providers_by_category": providers_by_category,
        "providers_by_status": providers_by_status,
        "models_by_type": models_by_type,
        "models_by_status": models_by_status,
        "nsfw_capable_models": nsfw_count,
    }
