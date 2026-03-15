"""Stats API endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from genapi_registry.db.session import get_db
from genapi_registry.services.stats_service import get_stats

router = APIRouter(tags=["Stats"])


@router.get("/stats")
async def get_registry_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get aggregate statistics about the registry."""
    return await get_stats(db)
