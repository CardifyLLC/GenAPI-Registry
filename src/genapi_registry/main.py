"""FastAPI application factory."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.api.v1.router import router as v1_router
from genapi_registry.config import settings
from genapi_registry.db.engine import engine
from genapi_registry.db.models import Model, Provider
from genapi_registry.db.session import get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS - allow all origins (public registry)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(v1_router)


@app.get("/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """Health check endpoint."""
    providers_count = (await db.execute(select(func.count(Provider.id)))).scalar_one()
    models_count = (await db.execute(select(func.count(Model.id)))).scalar_one()

    return {
        "status": "ok",
        "version": settings.app_version,
        "providers_count": providers_count,
        "models_count": models_count,
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API info."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": settings.app_description,
        "docs": "/docs",
        "api": "/api/v1",
        "endpoints": {
            "providers": "/api/v1/providers",
            "models": "/api/v1/models",
            "search": "/api/v1/search?q=<query>",
            "stats": "/api/v1/stats",
            "enums": "/api/v1/enums",
            "health": "/health",
        },
    }
