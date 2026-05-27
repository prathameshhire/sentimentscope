"""Tests for sentiment aggregation rules."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.schemas.analyze import (
    ClassifiedComment,
    Comment,
    KeywordGroups,
    SentimentResult,
    VideoMetadata,
)
from app.services.aggregate import build_analysis_response


def test_aggregation_percentages_sum_to_100_and_tie_breaks_positive() -> None:
    """Percentages should sum exactly to 100 and ties prefer positive."""
    response = build_analysis_response(
        video=_video(),
        classified_comments=[
            _classified("1", "positive", 0.9, likes=1),
            _classified("2", "negative", 0.7, likes=2),
            _classified("3", "neutral", 0.8, likes=3),
        ],
        comments_skipped=0,
        keywords=_keywords(),
        analyzed_at=datetime(2025, 1, 1, tzinfo=UTC),
    )

    assert response.summary.overall_label == "positive"
    total_pct = (
        response.summary.positive_pct
        + response.summary.neutral_pct
        + response.summary.negative_pct
    )
    assert round(total_pct, 1) == 100.0
    assert response.summary.average_confidence == 0.8


def test_aggregation_fills_daily_timeseries_gaps() -> None:
    """Daily time series should include zero-count days between min and max dates."""
    start = datetime(2025, 1, 1, tzinfo=UTC)
    response = build_analysis_response(
        video=_video(),
        classified_comments=[
            _classified("1", "positive", 0.9, published_at=start),
            _classified("2", "negative", 0.7, published_at=start + timedelta(days=2)),
        ],
        comments_skipped=0,
        keywords=_keywords(),
        analyzed_at=start,
    )

    assert [point.date for point in response.timeseries] == [
        "2025-01-01",
        "2025-01-02",
        "2025-01-03",
    ]
    assert response.timeseries[1].positive == 0


def test_aggregation_downsamples_long_ranges_to_weeks() -> None:
    """Ranges over 90 days should use Monday weekly buckets."""
    start = datetime(2025, 1, 1, tzinfo=UTC)
    response = build_analysis_response(
        video=_video(),
        classified_comments=[
            _classified("1", "positive", 0.9, published_at=start),
            _classified("2", "negative", 0.7, published_at=start + timedelta(days=120)),
        ],
        comments_skipped=0,
        keywords=_keywords(),
        analyzed_at=start,
    )

    assert response.timeseries[0].date == "2024-12-30"
    assert response.timeseries[1].date == "2025-01-06"


def test_aggregation_samples_sort_and_truncate() -> None:
    """Samples should sort by likes then recency and truncate long text."""
    long_text = "x" * 501
    response = build_analysis_response(
        video=_video(),
        classified_comments=[
            _classified(
                "older",
                "positive",
                0.9,
                likes=10,
                text="older",
                published_at=datetime(2025, 1, 1, tzinfo=UTC),
            ),
            _classified(
                "newer",
                "positive",
                0.8,
                likes=10,
                text=long_text,
                published_at=datetime(2025, 1, 2, tzinfo=UTC),
            ),
        ],
        comments_skipped=0,
        keywords=_keywords(),
        analyzed_at=datetime(2025, 1, 1, tzinfo=UTC),
    )

    assert response.samples.positive[0].id == "newer"
    assert len(response.samples.positive[0].text) == 500
    assert response.samples.positive[0].text.endswith("\u2026")


def _video() -> VideoMetadata:
    return VideoMetadata(
        id="abcDEF123_4",
        title="Example",
        channel_title="Channel",
        thumbnail_url="https://example.com/thumb.jpg",
        view_count=100,
        comment_count=2,
        published_at=datetime(2024, 1, 1, tzinfo=UTC),
    )


def _classified(
    comment_id: str,
    label: str,
    score: float,
    likes: int = 0,
    text: str = "hello",
    published_at: datetime | None = None,
) -> ClassifiedComment:
    return ClassifiedComment(
        comment=Comment(
            id=comment_id,
            text=text,
            author="Author",
            published_at=published_at
            or datetime(2025, 1, int(comment_id.isdigit()) + 1, tzinfo=UTC),
            like_count=likes,
            reply_count=0,
        ),
        sentiment=SentimentResult(
            label=label,
            score=score,
            scores={"positive": 0.0, "neutral": 0.0, "negative": 0.0} | {label: score},
        ),
    )


def _keywords() -> KeywordGroups:
    return KeywordGroups(overall=[], positive=[], neutral=[], negative=[])
