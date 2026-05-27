"""Runtime settings for SentimentScope."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    app_name: str = "SentimentScope"
    env: Literal["dev", "prod", "test"] = "dev"
    youtube_api_key: SecretStr | None = None
    model_name: str = "cardiffnlp/twitter-roberta-base-sentiment-latest"
    max_comments: int = Field(default=500, ge=1, le=5000)
    comments_per_page: int = Field(default=100, ge=1, le=100)
    cache_dir: str = "./data/cache"
    cache_ttl_seconds: int = Field(default=86_400, ge=1)
    cors_origins: str = "http://localhost:5173"
    log_level: str = "INFO"
    request_timeout_seconds: float = Field(default=30.0, gt=0)
    analysis_timeout_seconds: float = Field(default=90.0, gt=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        protected_namespaces=("settings_",),
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Return CORS origins from comma-separated or JSON list settings."""
        value = self.cors_origins.strip()
        if value.startswith("["):
            parsed = json.loads(value)
            if isinstance(parsed, list) and all(isinstance(item, str) for item in parsed):
                return parsed
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    def require_youtube_api_key(self) -> str:
        """Return the YouTube API key or raise if it is unavailable."""
        if self.youtube_api_key is None:
            raise RuntimeError("YOUTUBE_API_KEY is required outside test environments.")
        secret = self.youtube_api_key.get_secret_value().strip()
        if not secret or secret == "replace-me":
            raise RuntimeError("Set a real YOUTUBE_API_KEY in backend/.env.")
        return secret


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
