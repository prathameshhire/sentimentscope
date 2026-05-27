"""Application exception hierarchy and public error codes."""

from __future__ import annotations

from http import HTTPStatus


class SentimentScopeError(Exception):
    """Base class for expected SentimentScope errors."""

    code = "internal_error"
    default_message = "An unexpected error occurred."
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, message: str | None = None) -> None:
        """Create an application error with an optional public message."""
        self.message = message or self.default_message
        super().__init__(self.message)


class InvalidVideoUrlError(SentimentScopeError):
    """Raised when a submitted YouTube URL or video ID cannot be parsed."""

    code = "invalid_url"
    default_message = "Enter a valid YouTube URL or 11-character video ID."
    status_code = HTTPStatus.BAD_REQUEST


class VideoNotFoundError(SentimentScopeError):
    """Raised when the YouTube Data API cannot find a video."""

    code = "video_not_found"
    default_message = "That YouTube video could not be found."
    status_code = HTTPStatus.NOT_FOUND


class CommentsDisabledError(SentimentScopeError):
    """Raised when comments are disabled for a YouTube video."""

    code = "comments_disabled"
    default_message = "Comments are disabled for this video."
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY


class QuotaExceededError(SentimentScopeError):
    """Raised when the configured YouTube Data API key has exhausted quota."""

    code = "quota_exceeded"
    default_message = "The YouTube API quota has been exceeded. Try again later."
    status_code = HTTPStatus.SERVICE_UNAVAILABLE


class YouTubeApiError(SentimentScopeError):
    """Raised for upstream YouTube API failures that do not map to a narrower error."""

    code = "youtube_api_error"
    default_message = "YouTube could not complete this request. Try again later."
    status_code = HTTPStatus.BAD_GATEWAY
