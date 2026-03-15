"""Provider query service."""

from sqlalchemy import Select, cast, func, select, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from genapi_registry.db.models import Model, Provider


def _apply_provider_filters(
    query: Select,
    category: str | None = None,
    status: str | None = None,
    pricing_model: str | None = None,
    has_free_tier: bool | None = None,
) -> Select:
    """Apply common filters to a provider query."""
    if category:
        query = query.where(Provider.category == category)
    if status:
        query = query.where(Provider.status == status)
    if pricing_model:
        query = query.where(Provider.pricing_model == pricing_model)
    if has_free_tier is True:
        # Cross-DB compatible: cast JSON field to string and check for "true"
        query = query.where(
            Provider.free_tier.isnot(None),
            cast(Provider.free_tier["available"], String).in_(["true", "True", "1"]),
        )
    elif has_free_tier is False:
        query = query.where(
            (Provider.free_tier.is_(None))
            | cast(Provider.free_tier["available"], String).in_(["false", "False", "0", "null", "None"])
        )
    return query


async def list_providers(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 50,
    category: str | None = None,
    status: str | None = None,
    pricing_model: str | None = None,
    has_free_tier: bool | None = None,
    sort_by: str = "name",
) -> tuple[list[Provider], int]:
    """List providers with filtering and pagination.

    Returns:
        Tuple of (providers list, total count).
    """
    # Count query
    count_query = select(func.count(Provider.id))
    count_query = _apply_provider_filters(count_query, category, status, pricing_model, has_free_tier)
    total = (await session.execute(count_query)).scalar_one()

    # Data query
    query = select(Provider).options(selectinload(Provider.models))
    query = _apply_provider_filters(query, category, status, pricing_model, has_free_tier)

    # Sorting
    sort_column = getattr(Provider, sort_by, Provider.name)
    query = query.order_by(sort_column)

    # Pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await session.execute(query)
    providers = list(result.scalars().unique().all())

    return providers, total


async def get_provider_by_slug(session: AsyncSession, slug: str) -> Provider | None:
    """Get a single provider by slug with all models loaded."""
    query = select(Provider).where(Provider.slug == slug).options(selectinload(Provider.models))
    result = await session.execute(query)
    return result.scalar_one_or_none()
