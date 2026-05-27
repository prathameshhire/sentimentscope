"""YouTube Data API service."""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime
from typing import Any

from app.core.errors import (
    CommentsDisabledError,
    QuotaExceededError,
    VideoNotFoundError,
    YouTubeApiError,
)
from app.schemas.analyze import Comment, VideoMetadata

logger = logging.getLogger(__name__)


class YouTubeService:
    """Fetch video metadata and comments from the YouTube Data API v3."""

    def __init__(self, api_key: str, timeout: float = 30.0) -> None:
        """Create a YouTube service client for a configured API key."""
        self._timeout = timeout
        self._service = _build_youtube_client(api_key, timeout)

    async def get_video_metadata(self, video_id: str) -> VideoMetadata:
        """Return metadata for one YouTube video."""
        return await asyncio.to_thread(self._get_video_metadata_sync, video_id)

    async def fetch_comments(
        self,
        video_id: str,
        max_comments: int,
        per_page: int = 100,
    ) -> list[Comment]:
        """Fetch up to `max_comments` top-level comments for a YouTube video."""
        return await asyncio.to_thread(
            self._fetch_comments_sync,
            video_id,
            max_comments,
            per_page,
        )

    def _get_video_metadata_sync(self, video_id: str) -> VideoMetadata:
        try:
            response = (
                self._service.videos()
                .list(part="snippet,statistics", id=video_id)
                .execute(num_retries=2)
            )
        except Exception as exc:
            self._raise_mapped_error(exc)

        items = response.get("items", [])
        if not items:
            raise VideoNotFoundError()

        item = items[0]
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        thumbnails = snippet.get("thumbnails", {})
        thumbnail = (
            thumbnails.get("maxres")
            or thumbnails.get("standard")
            or thumbnails.get("high")
            or thumbnails.get("medium")
            or thumbnails.get("default")
            or {}
        )
        return VideoMetadata(
            id=video_id,
            title=str(snippet.get("title", "")),
            channel_title=str(snippet.get("channelTitle", "")),
            thumbnail_url=str(thumbnail.get("url", "")),
            view_count=_int_or_zero(statistics.get("viewCount")),
            comment_count=_int_or_zero(statistics.get("commentCount")),
            published_at=_parse_youtube_datetime(snippet.get("publishedAt")),
        )

    def _fetch_comments_sync(
        self,
        video_id: str,
        max_comments: int,
        per_page: int,
    ) -> list[Comment]:
        comments: list[Comment] = []
        page_token: str | None = None
        calls = 0

        while len(comments) < max_comments:
            max_results = min(per_page, max_comments - len(comments))
            try:
                request = self._service.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    maxResults=max_results,
                    order="relevance",
                    textFormat="plainText",
                    pageToken=page_token,
                )
                response = request.execute(num_retries=2)
                calls += 1
            except Exception as exc:
                self._raise_mapped_error(exc)

            for item in response.get("items", []):
                top_level = item.get("snippet", {}).get("topLevelComment", {})
                snippet = top_level.get("snippet", {})
                comments.append(
                    Comment(
                        id=str(top_level.get("id", item.get("id", ""))),
                        text=str(snippet.get("textDisplay", "")),
                        author=str(snippet.get("authorDisplayName", "Unknown")),
                        published_at=_parse_youtube_datetime(
                            snippet.get("publishedAt")
                        ),
                        like_count=_int_or_zero(snippet.get("likeCount")),
                        reply_count=_int_or_zero(
                            item.get("snippet", {}).get("totalReplyCount")
                        ),
                    )
                )
                if len(comments) >= max_comments:
                    break

            page_token = response.get("nextPageToken")
            if not page_token:
                break

        logger.info("Fetched %s comments using %s YouTube API calls", len(comments), calls)
        return comments

    def _raise_mapped_error(self, exc: Exception) -> None:
        if isinstance(exc, TimeoutError):
            raise YouTubeApiError(
                "YouTube took too long to respond. Try again shortly."
            ) from exc

        status, reason = _extract_http_error(exc)
        if status == 404:
            raise VideoNotFoundError() from exc
        if status == 403 and "commentsdisabled" in reason:
            raise CommentsDisabledError() from exc
        if status == 403 and "quotaexceeded" in reason:
            raise QuotaExceededError() from exc
        if status:
            raise YouTubeApiError() from exc
        raise exc


def _parse_youtube_datetime(value: object) -> datetime:
    if not isinstance(value, str) or not value:
        return datetime.now(UTC)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(UTC)
    return parsed.astimezone(UTC)


def _int_or_zero(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _extract_http_error(exc: Exception) -> tuple[int | None, str]:
    status = getattr(getattr(exc, "resp", None), "status", None)
    content = getattr(exc, "content", b"")
    reason_parts: list[str] = []
    if isinstance(content, bytes):
        content_text = content.decode("utf-8", errors="ignore")
    else:
        content_text = str(content)
    if content_text:
        reason_parts.append(content_text)
        try:
            body = json.loads(content_text)
            errors = body.get("error", {}).get("errors", [])
            for item in errors:
                reason_parts.append(str(item.get("reason", "")))
        except json.JSONDecodeError:
            pass
    reason_parts.append(str(getattr(exc, "reason", "")))
    return status, " ".join(reason_parts).lower()


def _build_youtube_client(api_key: str, timeout: float) -> Any:
    import httplib2
    from googleapiclient.discovery import build

    return build(
        "youtube",
        "v3",
        developerKey=api_key,
        http=httplib2.Http(timeout=timeout),
        cache_discovery=False,
    )
