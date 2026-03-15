"""Pydantic schemas for search responses."""

from pydantic import BaseModel

from .model import ModelSummary
from .provider import ProviderSummary


class SearchResult(BaseModel):
    """Combined search result."""

    providers: list[ProviderSummary]
    models: list[ModelSummary]
    total_providers: int
    total_models: int
