"""YouTube URL parsing helpers."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

from app.core.errors import InvalidVideoUrlError

VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
}


def extract_video_id(url: str) -> str:
    """Extract a YouTube video ID from a URL or bare 11-character ID."""
    candidate = url.strip()
    if VIDEO_ID_PATTERN.fullmatch(candidate):
        return candidate

    parsed = urlparse(candidate)
    host = parsed.netloc.lower()
    path_parts = [part for part in parsed.path.split("/") if part]

    if host == "youtu.be" and path_parts and VIDEO_ID_PATTERN.fullmatch(path_parts[0]):
        return path_parts[0]

    if host in YOUTUBE_HOSTS:
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if VIDEO_ID_PATTERN.fullmatch(video_id):
                return video_id

        if len(path_parts) >= 2 and path_parts[0] == "shorts":
            video_id = path_parts[1]
            if VIDEO_ID_PATTERN.fullmatch(video_id):
                return video_id

    raise InvalidVideoUrlError()
