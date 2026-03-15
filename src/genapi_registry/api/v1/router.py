"""Aggregated v1 API router."""

from fastapi import APIRouter

from . import enums, models, providers, search, stats

router = APIRouter(prefix="/api/v1")
router.include_router(providers.router)
router.include_router(models.router)
router.include_router(search.router)
router.include_router(stats.router)
router.include_router(enums.router)
