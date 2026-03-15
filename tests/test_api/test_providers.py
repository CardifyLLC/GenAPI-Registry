"""Tests for provider API endpoints."""

import pytest
import pytest_asyncio
from httpx import AsyncClient

from genapi_registry.db.models import Model, Provider


@pytest_asyncio.fixture
async def seeded_db(db_session):
    """Seed the test database with sample providers."""
    provider = Provider(
        slug="test-openai",
        name="Test OpenAI",
        description="Test provider",
        website="https://openai.com",
        status="active",
        category="first_party",
        auth_method="api_key",
        pricing_model="per_generation",
        free_tier={"available": False},
    )
    db_session.add(provider)
    await db_session.flush()

    model = Model(
        provider_id=provider.id,
        slug="dall-e-3",
        name="DALL-E 3",
        type="text_to_image",
        status="active",
        method="POST",
        async_mode=False,
        input={"text_prompt": True, "negative_prompt": False},
        output={"formats": ["png", "jpg"]},
        content_policy={"nsfw_allowed": False},
        pricing=[{"price_per_unit": 0.04, "unit": "image", "currency": "USD"}],
    )
    db_session.add(model)
    await db_session.commit()
    return provider


@pytest.mark.asyncio
async def test_list_providers(client: AsyncClient, seeded_db):
    """GET /api/v1/providers should return providers."""
    response = await client.get("/api/v1/providers")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1
    assert data["items"][0]["slug"] == "test-openai"


@pytest.mark.asyncio
async def test_get_provider_by_slug(client: AsyncClient, seeded_db):
    """GET /api/v1/providers/{slug} should return provider detail."""
    response = await client.get("/api/v1/providers/test-openai")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "test-openai"
    assert len(data["models"]) == 1
    assert data["models"][0]["slug"] == "dall-e-3"


@pytest.mark.asyncio
async def test_get_provider_not_found(client: AsyncClient, seeded_db):
    """GET /api/v1/providers/{slug} should 404 for unknown slug."""
    response = await client.get("/api/v1/providers/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_filter_by_category(client: AsyncClient, seeded_db):
    """Filter providers by category."""
    response = await client.get("/api/v1/providers?category=first_party")
    assert response.status_code == 200
    data = response.json()
    assert all(p["category"] == "first_party" for p in data["items"])


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient, seeded_db):
    """Health endpoint should return status."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["providers_count"] >= 1


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Root endpoint should return API info."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "GenAPI" in data["name"]
