"""Test configuration and fixtures."""

import asyncio
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from genapi_registry.db.base import Base
from genapi_registry.db.session import get_db
from genapi_registry.main import app

# Use in-memory SQLite for fast isolated tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_engine():
    """Create a test database engine with tables."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_engine) -> AsyncGenerator[AsyncClient, None]:
    """Create a test HTTP client with DB dependency override."""
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_provider_data() -> dict:
    """Sample valid provider data for testing."""
    return {
        "slug": "test-provider",
        "name": "Test Provider",
        "description": "A test provider for unit tests",
        "website": "https://test-provider.example.com",
        "docs_url": "https://docs.test-provider.example.com",
        "api_base_url": "https://api.test-provider.example.com",
        "status": "active",
        "category": "first_party",
        "auth_method": "api_key",
        "social": {
            "twitter": "https://x.com/testprovider",
            "discord": None,
            "github": "https://github.com/test-provider",
        },
        "free_tier": {"available": True, "details": "100 free images per month", "monthly_limit": 100},
        "pricing_model": "per_generation",
        "meta": {
            "last_verified": "2026-03-15",
            "added_date": "2026-03-15",
            "contributors": ["test-user"],
        },
        "models": [
            {
                "slug": "test-model-v1",
                "name": "Test Model v1",
                "model_id": "test-model-v1",
                "type": "text_to_image",
                "status": "active",
                "endpoint": "/v1/generate",
                "method": "POST",
                "async_mode": False,
                "input": {
                    "text_prompt": True,
                    "negative_prompt": True,
                    "reference_image": False,
                    "seed": True,
                    "prompt_max_length": 2000,
                },
                "output": {
                    "formats": ["png", "jpg", "webp"],
                    "resolutions": ["512x512", "1024x1024"],
                    "max_width": 1024,
                    "max_height": 1024,
                },
                "content_policy": {"nsfw_allowed": False, "safety_filter": True},
                "pricing": [
                    {
                        "tier": "standard",
                        "quality": "standard",
                        "price_per_unit": 0.02,
                        "unit": "image",
                        "currency": "USD",
                    }
                ],
                "rate_limits": {"requests_per_minute": 60},
                "average_latency_ms": 3000,
                "last_updated": "2026-01-15",
            }
        ],
    }


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    """Create a temporary data directory for testing."""
    providers_dir = tmp_path / "providers"
    providers_dir.mkdir()
    return providers_dir
