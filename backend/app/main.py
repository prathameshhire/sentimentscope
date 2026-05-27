"""FastAPI application entrypoint."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.config import get_settings
from app.core.errors import SentimentScopeError
from app.core.logging import configure_logging, log_request_middleware
from app.services.cache import AnalysisCache
from app.services.sentiment import SentimentService
from app.services.youtube import YouTubeService

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize shared settings and services."""
    settings = get_settings()
    configure_logging(settings.env, settings.log_level)
    app.state.settings = settings
    app.state.analysis_cache = AnalysisCache(settings.cache_dir, settings.cache_ttl_seconds)

    if settings.env != "test":
        api_key = settings.require_youtube_api_key()
        app.state.youtube_service = YouTubeService(
            api_key=api_key,
            timeout=settings.request_timeout_seconds,
        )
        app.state.sentiment_service = SentimentService(settings.model_name)
    else:
        app.state.youtube_service = None
        app.state.sentiment_service = None

    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=False,
    )
    app.middleware("http")(log_request_middleware)
    app.include_router(api_router, prefix="/api/v1")
    app.add_exception_handler(SentimentScopeError, sentiment_scope_error_handler)
    app.add_exception_handler(Exception, unexpected_error_handler)
    return app


async def sentiment_scope_error_handler(
    _request: Request,
    exc: Exception,
) -> JSONResponse:
    """Return a stable JSON error response for expected application failures."""
    if not isinstance(exc, SentimentScopeError):
        return await unexpected_error_handler(_request, exc)
    return JSONResponse(
        status_code=int(exc.status_code),
        content={"error": {"code": exc.code, "message": exc.message}},
    )


async def unexpected_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    """Return a stable JSON error response for unexpected failures."""
    logger.exception("Unhandled application error", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_error",
                "message": "An unexpected error occurred.",
            }
        },
    )


app = create_app()
