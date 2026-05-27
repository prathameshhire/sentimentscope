"""Integration tests for the analyze endpoint with mocked services."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.api.deps import (
    get_analysis_cache,
    get_sentiment_service,
    get_settings_dep,
    get_youtube_service,
)
from app.config import Settings
from app.main import app
from app.schemas.analyze import AnalyzeResponse, Comment, SentimentResult, VideoMetadata


def test_analyze_happy_path_and_cache(client: TestClient) -> None:
    """A mocked happy path should return data, then a cached response."""
    cache = FakeCache()
    app.dependency_overrides[get_youtube_service] = lambda: FakeYouTubeService()
    app.dependency_overrides[get_sentiment_service] = lambda: FakeSentimentService()
    app.dependency_overrides[get_analysis_cache] = lambda: cache

    first = client.post(
        "/api/v1/analyze",
        json={"url": "https://www.youtube.com/watch?v=abcDEF123_4", "max_comments": 2},
    )
    second = client.post(
        "/api/v1/analyze",
        json={"url": "https://www.youtube.com/watch?v=abcDEF123_4", "max_comments": 2},
    )

    assert first.status_code == 200
    assert first.json()["cached"] is False
    assert first.json()["comments_analyzed"] == 2
    assert first.json()["distribution"] == {"positive": 1, "neutral": 1, "negative": 0}
    assert second.status_code == 200
    assert second.json()["cached"] is True


def test_analyze_invalid_url_returns_stable_error(client: TestClient) -> None:
    """Invalid URLs should use the public error response shape."""
    cache = FakeCache()
    app.dependency_overrides[get_youtube_service] = lambda: FakeYouTubeService()
    app.dependency_overrides[get_sentiment_service] = lambda: FakeSentimentService()
    app.dependency_overrides[get_analysis_cache] = lambda: cache

    response = client.post("/api/v1/analyze", json={"url": "not-a-video!"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_url"


def test_analyze_youtube_timeout_returns_stable_error(client: TestClient) -> None:
    """Slow YouTube responses should become a public upstream error."""
    cache = FakeCache()
    app.dependency_overrides[get_settings_dep] = lambda: Settings(
        analysis_timeout_seconds=0.01
    )
    app.dependency_overrides[get_youtube_service] = lambda: FakeSlowYouTubeService()
    app.dependency_overrides[get_sentiment_service] = lambda: FakeSentimentService()
    app.dependency_overrides[get_analysis_cache] = lambda: cache

    response = client.post(
        "/api/v1/analyze",
        json={"url": "https://www.youtube.com/watch?v=abcDEF123_4", "max_comments": 1},
    )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "youtube_api_error"


class FakeYouTubeService:
    """Mock YouTube service used by endpoint tests."""

    async def get_video_metadata(self, video_id: str) -> VideoMetadata:
        """Return fixed video metadata."""
        return VideoMetadata(
            id=video_id,
            title="Example",
            channel_title="Channel",
            thumbnail_url="https://example.com/thumb.jpg",
            view_count=100,
            comment_count=2,
            published_at=datetime(2024, 1, 1, tzinfo=UTC),
        )

    async def fetch_comments(
        self,
        video_id: str,
        max_comments: int,
        per_page: int = 100,
    ) -> list[Comment]:
        """Return comments with enough repeated words for keyword extraction."""
        return [
            Comment(
                id="1",
                text="Great camera review camera",
                author="A",
                published_at=datetime(2024, 1, 2, tzinfo=UTC),
                like_count=3,
                reply_count=0,
            ),
            Comment(
                id="2",
                text="Okay camera review camera",
                author="B",
                published_at=datetime(2024, 1, 3, tzinfo=UTC),
                like_count=2,
                reply_count=0,
            ),
        ][:max_comments]


class FakeSlowYouTubeService:
    """Mock YouTube service that exceeds the endpoint timeout."""

    async def get_video_metadata(self, video_id: str) -> VideoMetadata:
        """Return metadata too slowly."""
        await asyncio.sleep(1)
        return VideoMetadata(
            id=video_id,
            title="Example",
            channel_title="Channel",
            thumbnail_url="https://example.com/thumb.jpg",
            view_count=100,
            comment_count=2,
            published_at=datetime(2024, 1, 1, tzinfo=UTC),
        )

    async def fetch_comments(
        self,
        video_id: str,
        max_comments: int,
        per_page: int = 100,
    ) -> list[Comment]:
        """Return comments too slowly."""
        await asyncio.sleep(1)
        return []


class FakeSentimentService:
    """Mock sentiment service used by endpoint tests."""

    def classify_batch(self, texts: list[str], batch_size: int = 32) -> list[SentimentResult]:
        """Return deterministic sentiment results for submitted texts."""
        labels = ["positive", "neutral"]
        return [
            SentimentResult(
                label=labels[index],
                score=0.9,
                scores={"positive": 0.9, "neutral": 0.1, "negative": 0.0},
            )
            for index, _text in enumerate(texts)
        ]


class FakeCache:
    """In-memory cache matching the AnalysisCache surface."""

    def __init__(self) -> None:
        self.values: dict[str, AnalyzeResponse] = {}

    def get(self, video_id: str) -> AnalyzeResponse | None:
        """Return a cached value."""
        return self.values.get(video_id)

    def set(self, video_id: str, value: AnalyzeResponse) -> None:
        """Store a cached value."""
        self.values[video_id] = value
