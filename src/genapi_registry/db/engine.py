"""Async SQLAlchemy engine configuration."""

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from genapi_registry.config import settings

engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.log_level == "DEBUG",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)
