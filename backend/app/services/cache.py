"""Local analysis cache."""

from __future__ import annotations

from typing import Any

from app.schemas.analyze import AnalyzeResponse


class AnalysisCache:
    """Cache serialized analysis responses by YouTube video ID."""

    def __init__(self, cache_dir: str, ttl: int) -> None:
        """Create a disk-backed cache when diskcache is installed."""
        self._ttl = ttl
        self._memory_cache: dict[str, str] = {}
        try:
            from diskcache import Cache

            self._cache: Any = Cache(cache_dir)
        except ImportError:
            self._cache = None

    def get(self, video_id: str) -> AnalyzeResponse | None:
        """Return a cached analysis response, if present."""
        raw = (
            self._cache.get(video_id)
            if self._cache is not None
            else self._memory_cache.get(video_id)
        )
        if raw is None:
            return None
        return AnalyzeResponse.model_validate_json(str(raw))

    def set(self, video_id: str, value: AnalyzeResponse) -> None:
        """Store an analysis response for the configured TTL."""
        payload = value.model_copy(update={"cached": False}).model_dump_json()
        if self._cache is not None:
            self._cache.set(video_id, payload, expire=self._ttl)
            return
        self._memory_cache[video_id] = payload
