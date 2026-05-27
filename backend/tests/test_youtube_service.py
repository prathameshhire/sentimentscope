"""Tests for YouTube service response normalization and errors."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from app.core.errors import CommentsDisabledError, QuotaExceededError, VideoNotFoundError
from app.services.youtube import YouTubeService


@pytest.mark.asyncio
async def test_get_video_metadata_success() -> None:
    """Normalize video metadata from the YouTube Data API response."""
    fake = FakeYouTubeService(video_response=_video_response())
    with patch("app.services.youtube._build_youtube_client", return_value=fake):
        service = YouTubeService("key")

    metadata = await service.get_video_metadata("abcDEF123_4")

    assert metadata.title == "Example"
    assert metadata.view_count == 42
    assert metadata.comment_count == 7


@pytest.mark.asyncio
async def test_fetch_comments_success() -> None:
    """Normalize top-level comment thread response items."""
    fake = FakeYouTubeService(comment_response=_comments_response())
    with patch("app.services.youtube._build_youtube_client", return_value=fake):
        service = YouTubeService("key")

    comments = await service.fetch_comments("abcDEF123_4", max_comments=5)

    assert len(comments) == 1
    assert comments[0].text == "Great video"
    assert comments[0].like_count == 3


@pytest.mark.asyncio
async def test_fetch_comments_handles_missing_timestamp() -> None:
    """Missing comment timestamps should not fail the whole analysis."""
    response = _comments_response()
    del response["items"][0]["snippet"]["topLevelComment"]["snippet"]["publishedAt"]
    fake = FakeYouTubeService(comment_response=response)
    with patch("app.services.youtube._build_youtube_client", return_value=fake):
        service = YouTubeService("key")

    comments = await service.fetch_comments("abcDEF123_4", max_comments=5)

    assert len(comments) == 1
    assert comments[0].published_at.tzinfo is not None


@pytest.mark.asyncio
async def test_get_video_metadata_not_found() -> None:
    """An empty videos response maps to video_not_found."""
    fake = FakeYouTubeService(video_response={"items": []})
    with patch("app.services.youtube._build_youtube_client", return_value=fake):
        service = YouTubeService("key")

    with pytest.raises(VideoNotFoundError):
        await service.get_video_metadata("abcDEF123_4")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("reason", "expected_error"),
    [
        ("commentsDisabled", CommentsDisabledError),
        ("quotaExceeded", QuotaExceededError),
    ],
)
async def test_fetch_comments_maps_403_reasons(
    reason: str,
    expected_error: type[Exception],
) -> None:
    """Map YouTube 403 reason codes to stable application errors."""
    fake = FakeYouTubeService(comment_error=FakeHttpError(403, reason))
    with patch("app.services.youtube._build_youtube_client", return_value=fake):
        service = YouTubeService("key")

    with pytest.raises(expected_error):
        await service.fetch_comments("abcDEF123_4", max_comments=5)


class FakeHttpError(Exception):
    """Minimal stand-in for googleapiclient.errors.HttpError."""

    def __init__(self, status: int, reason: str) -> None:
        self.resp = type("Resp", (), {"status": status})()
        self.content = (
            f'{{"error":{{"errors":[{{"reason":"{reason}"}}],"message":"boom"}}}}'
        ).encode()
        super().__init__(reason)


class FakeRequest:
    """Request object with a configurable execute response."""

    def __init__(self, response: dict | None = None, error: Exception | None = None) -> None:
        self._response = response or {}
        self._error = error

    def execute(self, num_retries: int = 0) -> dict:
        """Return a response or raise the configured error."""
        if self._error:
            raise self._error
        return self._response


class FakeResource:
    """Resource object exposing the google client `list` method."""

    def __init__(self, response: dict | None = None, error: Exception | None = None) -> None:
        self._response = response
        self._error = error

    def list(self, **_kwargs: object) -> FakeRequest:
        """Return a fake request for the configured response."""
        return FakeRequest(self._response, self._error)


class FakeYouTubeService:
    """Minimal YouTube service surface used by tests."""

    def __init__(
        self,
        video_response: dict | None = None,
        comment_response: dict | None = None,
        comment_error: Exception | None = None,
    ) -> None:
        self._video_response = video_response or _video_response()
        self._comment_response = comment_response or _comments_response()
        self._comment_error = comment_error

    def videos(self) -> FakeResource:
        """Return the fake videos resource."""
        return FakeResource(self._video_response)

    def commentThreads(self) -> FakeResource:  # noqa: N802
        """Return the fake comments resource."""
        return FakeResource(self._comment_response, self._comment_error)


def _video_response() -> dict:
    return {
        "items": [
            {
                "snippet": {
                    "title": "Example",
                    "channelTitle": "Channel",
                    "publishedAt": "2024-01-01T00:00:00Z",
                    "thumbnails": {"high": {"url": "https://example.com/thumb.jpg"}},
                },
                "statistics": {"viewCount": "42", "commentCount": "7"},
            }
        ]
    }


def _comments_response() -> dict:
    return {
        "items": [
            {
                "id": "thread-1",
                "snippet": {
                    "totalReplyCount": 2,
                    "topLevelComment": {
                        "id": "comment-1",
                        "snippet": {
                            "textDisplay": "Great video",
                            "authorDisplayName": "Prath",
                            "publishedAt": "2024-01-02T00:00:00Z",
                            "likeCount": 3,
                        },
                    },
                },
            }
        ]
    }
