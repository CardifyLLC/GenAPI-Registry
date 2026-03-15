"""Model query service."""

from sqlalchemy import Select, cast, func, select, String
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.models import Model, Provider


def _apply_model_filters(
    query: Select,
    model_type: str | None = None,
    provider_slug: str | None = None,
    status: str | None = None,
    nsfw_allowed: bool | None = None,
    has_reference_image: bool | None = None,
    has_negative_prompt: bool | None = None,
    has_controlnet: bool | None = None,
    has_seed: bool | None = None,
    async_mode: bool | None = None,
    output_format: str | None = None,
) -> Select:
    """Apply filters to a model query."""
    if model_type:
        query = query.where(Model.type == model_type)
    if provider_slug:
        query = query.join(Provider).where(Provider.slug == provider_slug)
    if status:
        query = query.where(Model.status == status)
    if nsfw_allowed is not None:
        val_str = "true" if nsfw_allowed else "false"
        query = query.where(cast(Model.content_policy["nsfw_allowed"], String).in_([val_str, val_str.title()]))
    if has_reference_image is not None:
        val_str = "true" if has_reference_image else "false"
        query = query.where(cast(Model.input["reference_image"], String).in_([val_str, val_str.title()]))
    if has_negative_prompt is not None:
        val_str = "true" if has_negative_prompt else "false"
        query = query.where(cast(Model.input["negative_prompt"], String).in_([val_str, val_str.title()]))
    if has_controlnet is not None:
        val_str = "true" if has_controlnet else "false"
        query = query.where(cast(Model.input["controlnet"], String).in_([val_str, val_str.title()]))
    if has_seed is not None:
        val_str = "true" if has_seed else "false"
        query = query.where(cast(Model.input["seed"], String).in_([val_str, val_str.title()]))
    if async_mode is not None:
        query = query.where(Model.async_mode == async_mode)
    if output_format:
        # Check if the format appears in the output.formats JSON string
        query = query.where(cast(Model.output["formats"], String).contains(f'"{output_format}"'))
    return query


async def list_models(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 50,
    model_type: str | None = None,
    provider_slug: str | None = None,
    status: str | None = None,
    nsfw_allowed: bool | None = None,
    has_reference_image: bool | None = None,
    has_negative_prompt: bool | None = None,
    has_controlnet: bool | None = None,
    has_seed: bool | None = None,
    async_mode: bool | None = None,
    output_format: str | None = None,
    sort_by: str = "name",
) -> tuple[list[dict], int]:
    """List models with filtering and pagination.

    Returns:
        Tuple of (model dicts with provider info, total count).
    """
    # Build base query with provider join for provider info
    base_filter_kwargs = dict(
        model_type=model_type,
        provider_slug=provider_slug,
        status=status,
        nsfw_allowed=nsfw_allowed,
        has_reference_image=has_reference_image,
        has_negative_prompt=has_negative_prompt,
        has_controlnet=has_controlnet,
        has_seed=has_seed,
        async_mode=async_mode,
        output_format=output_format,
    )

    # Count query
    count_query = select(func.count(Model.id))
    if provider_slug:
        count_query = count_query.join(Provider)
    count_query = _apply_model_filters(count_query, **base_filter_kwargs)
    total = (await session.execute(count_query)).scalar_one()

    # Data query with provider info
    query = select(Model, Provider.slug, Provider.name, Provider.category).join(Provider)
    query = _apply_model_filters(query, **base_filter_kwargs)

    # Sorting
    sort_column = getattr(Model, sort_by, Model.name)
    query = query.order_by(sort_column)

    # Pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await session.execute(query)
    rows = result.all()

    models = []
    for model, prov_slug, prov_name, prov_category in rows:
        model_dict = {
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
        models.append(model_dict)

    return models, total


async def get_model_by_slugs(
    session: AsyncSession,
    provider_slug: str,
    model_slug: str,
) -> dict | None:
    """Get a single model by provider slug and model slug."""
    query = (
        select(Model, Provider.slug, Provider.name, Provider.category)
        .join(Provider)
        .where(Provider.slug == provider_slug, Model.slug == model_slug)
    )
    result = await session.execute(query)
    row = result.one_or_none()

    if row is None:
        return None

    model, prov_slug, prov_name, prov_category = row
    return {
        **{c.key: getattr(model, c.key) for c in Model.__table__.columns},
        "provider_slug": prov_slug,
        "provider_name": prov_name,
        "provider_category": prov_category,
    }
