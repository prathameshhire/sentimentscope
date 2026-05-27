"""Tests for keyword extraction."""

from __future__ import annotations

from app.services.keywords import extract_keywords


def test_extract_keywords_scores_repeated_terms() -> None:
    """Repeated meaningful terms should be returned with normalized scores."""
    keywords = extract_keywords(
        [
            "I love this camera review and the camera samples",
            "The camera review was helpful and clear",
            "Helpful camera tips with clear examples",
        ],
        top_k=5,
    )

    assert keywords
    assert keywords[0].score == 1
    assert "camera" in {keyword.term for keyword in keywords}


def test_extract_keywords_handles_tiny_buckets() -> None:
    """Small buckets should fall back to a permissive TF-IDF config."""
    keywords = extract_keywords(["Amazing video with useful lighting tips"], top_k=3)

    assert keywords
    assert all(keyword.score <= 1 for keyword in keywords)


def test_extract_keywords_filters_noise() -> None:
    """URLs, mentions, and numeric-only terms should not dominate output."""
    keywords = extract_keywords(
        ["Visit https://example.com @person 12345 camera camera"],
        top_k=5,
    )
    terms = {keyword.term for keyword in keywords}

    assert "https" not in terms
    assert "person" not in terms
    assert "12345" not in terms
