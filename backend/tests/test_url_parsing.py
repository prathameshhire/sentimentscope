"""Tests for YouTube URL parsing."""

from __future__ import annotations

import pytest

from app.core.errors import InvalidVideoUrlError
from app.utils.url_parsing import extract_video_id


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("https://www.youtube.com/watch?v=abcDEF123_4", "abcDEF123_4"),
        ("https://m.youtube.com/watch?v=abcDEF123_4", "abcDEF123_4"),
        ("https://youtu.be/abcDEF123_4", "abcDEF123_4"),
        ("https://www.youtube.com/shorts/abcDEF123_4", "abcDEF123_4"),
        ("abcDEF123_4", "abcDEF123_4"),
    ],
)
def test_extract_video_id_valid_forms(value: str, expected: str) -> None:
    """Extract video IDs from supported URL forms."""
    assert extract_video_id(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "https://example.com/watch?v=abcDEF123_4",
        "https://www.youtube.com/watch?v=too-short",
        "https://youtu.be/not-valid!",
        "abcDEF123",
    ],
)
def test_extract_video_id_invalid_forms(value: str) -> None:
    """Reject unsupported or malformed YouTube inputs."""
    with pytest.raises(InvalidVideoUrlError):
        extract_video_id(value)
