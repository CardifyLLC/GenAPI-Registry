"""Import validated YAML data into PostgreSQL with upsert logic."""

import logging
import uuid
from datetime import date
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.models import Model, Provider

logger = logging.getLogger(__name__)


def _parse_date(value: str | None) -> date | None:
    """Parse a date string (YYYY-MM-DD) to a date object."""
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def _build_provider(data: dict, yaml_hash: str) -> dict:
    """Extract provider-level fields from YAML data."""
    return {
        "slug": data["slug"],
        "name": data["name"],
        "description": data["description"],
        "website": data["website"],
        "docs_url": data.get("docs_url"),
        "api_base_url": data.get("api_base_url"),
        "status": data["status"],
        "category": data["category"],
        "auth_method": data.get("auth_method", "api_key"),
        "pricing_model": data.get("pricing_model"),
        "social": data.get("social"),
        "free_tier": data.get("free_tier"),
        "meta": data.get("meta"),
        "yaml_hash": yaml_hash,
    }


def _build_model(model_data: dict, provider_id: uuid.UUID) -> dict:
    """Extract model-level fields from YAML data."""
    return {
        "provider_id": provider_id,
        "slug": model_data["slug"],
        "name": model_data["name"],
        "model_id": model_data.get("model_id"),
        "type": model_data["type"],
        "types": model_data.get("types"),
        "status": model_data["status"],
        "endpoint": model_data.get("endpoint"),
        "method": model_data.get("method", "POST"),
        "async_mode": model_data.get("async_mode", False),
        "input": model_data.get("input"),
        "output": model_data.get("output"),
        "content_policy": model_data.get("content_policy"),
        "pricing": model_data.get("pricing"),
        "rate_limits": model_data.get("rate_limits"),
        "average_latency_ms": model_data.get("average_latency_ms"),
        "last_updated": _parse_date(model_data.get("last_updated")),
        "upstream_provider": model_data.get("upstream_provider"),
        "upstream_model_id": model_data.get("upstream_model_id"),
    }


async def upsert_provider(session: AsyncSession, data: dict, yaml_hash: str) -> tuple[str, str]:
    """Upsert a single provider and its models into the database.

    Returns:
        Tuple of (slug, action) where action is 'created', 'updated', or 'skipped'.
    """
    slug = data["slug"]

    # Check if provider exists
    result = await session.execute(select(Provider).where(Provider.slug == slug))
    existing = result.scalar_one_or_none()

    if existing is not None:
        # Skip if unchanged
        if existing.yaml_hash == yaml_hash:
            logger.debug(f"Provider '{slug}' unchanged, skipping")
            return slug, "skipped"

        # Update existing provider
        provider_fields = _build_provider(data, yaml_hash)
        for key, value in provider_fields.items():
            setattr(existing, key, value)

        provider = existing
        action = "updated"
        logger.info(f"Updating provider '{slug}'")
    else:
        # Create new provider
        provider = Provider(**_build_provider(data, yaml_hash))
        session.add(provider)
        action = "created"
        logger.info(f"Creating provider '{slug}'")

    # Flush to get provider.id for model foreign keys
    await session.flush()

    # Delete existing models for this provider (we replace them all on update)
    if action == "updated":
        result = await session.execute(select(Model).where(Model.provider_id == provider.id))
        for old_model in result.scalars().all():
            await session.delete(old_model)
        await session.flush()

    # Create models
    for model_data in data.get("models", []):
        model = Model(**_build_model(model_data, provider.id))
        session.add(model)

    return slug, action


async def import_all_providers(
    session: AsyncSession,
    providers: list[tuple[dict, str, Path]],
) -> dict[str, int]:
    """Import all validated providers into the database.

    Args:
        session: Async database session.
        providers: List of (data, hash, path) tuples.

    Returns:
        Dict with counts: {'created': N, 'updated': N, 'skipped': N, 'errors': N}
    """
    counts = {"created": 0, "updated": 0, "skipped": 0, "errors": 0}

    for data, yaml_hash, path in providers:
        try:
            slug, action = await upsert_provider(session, data, yaml_hash)
            counts[action] += 1
        except Exception as e:
            logger.error(f"Error importing {path.name}: {e}")
            counts["errors"] += 1

    await session.commit()

    logger.info(
        f"Import complete: {counts['created']} created, {counts['updated']} updated, "
        f"{counts['skipped']} skipped, {counts['errors']} errors"
    )
    return counts
