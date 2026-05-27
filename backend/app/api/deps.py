"""FastAPI dependency helpers."""

from __future__ import annotations

from typing import cast

from fastapi import Request

from app.config import Settings
from app.services.cache import AnalysisCache
from app.services.sentiment import SentimentService
from app.services.youtube import YouTubeService


def get_settings_dep(request: Request) -> Settings:
    """Return application settings from app state."""
    return cast(Settings, request.app.state.settings)


def get_youtube_service(request: Request) -> YouTubeService:
    """Return the shared YouTube service."""
    return cast(YouTubeService, request.app.state.youtube_service)


def get_sentiment_service(request: Request) -> SentimentService:
    """Return the shared sentiment service."""
    return cast(SentimentService, request.app.state.sentiment_service)


def get_analysis_cache(request: Request) -> AnalysisCache:
    """Return the shared analysis cache."""
    return cast(AnalysisCache, request.app.state.analysis_cache)
