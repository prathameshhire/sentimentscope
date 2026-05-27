"""Health endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app import APP_VERSION
from app.api.deps import get_settings_dep
from app.config import Settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health(settings: Settings = Depends(get_settings_dep)) -> dict[str, str]:
    """Return service health and model metadata."""
    return {"status": "ok", "model": settings.model_name, "version": APP_VERSION}
