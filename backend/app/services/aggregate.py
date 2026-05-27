"""Pure aggregation helpers for sentiment analysis responses."""

from __future__ import annotations

from collections import Counter
from datetime import UTC, date, datetime, timedelta

from app.schemas.analyze import (
    AnalyzeResponse,
    ClassifiedComment,
    KeywordGroups,
    SampleComment,
    SentimentDistribution,
    SentimentSamples,
    SentimentSummary,
    SentimentTimeseriesPoint,
    VideoMetadata,
)
from app.schemas.common import SentimentLabel

LABELS: tuple[SentimentLabel, SentimentLabel, SentimentLabel] = (
    "positive",
    "neutral",
    "negative",
)


def build_analysis_response(
    video: VideoMetadata,
    classified_comments: list[ClassifiedComment],
    comments_skipped: int,
    keywords: KeywordGroups,
    cached: bool = False,
    analyzed_at: datetime | None = None,
) -> AnalyzeResponse:
    """Build a complete API response from classified comments."""
    distribution = _distribution(classified_comments)
    return AnalyzeResponse(
        video=video,
        analyzed_at=analyzed_at or datetime.now(UTC),
        cached=cached,
        comments_analyzed=len(classified_comments),
        comments_skipped=comments_skipped,
        summary=_summary(classified_comments, distribution),
        distribution=SentimentDistribution(
            positive=distribution["positive"],
            neutral=distribution["neutral"],
            negative=distribution["negative"],
        ),
        timeseries=_timeseries(classified_comments),
        keywords=keywords,
        samples=_samples(classified_comments),
    )


def _distribution(classified_comments: list[ClassifiedComment]) -> dict[SentimentLabel, int]:
    counter: Counter[SentimentLabel] = Counter(
        item.sentiment.label for item in classified_comments
    )
    return {label: counter.get(label, 0) for label in LABELS}


def _summary(
    classified_comments: list[ClassifiedComment],
    distribution: dict[SentimentLabel, int],
) -> SentimentSummary:
    total = len(classified_comments)
    if total == 0:
        return SentimentSummary(
            overall_label="neutral",
            positive_pct=0.0,
            neutral_pct=0.0,
            negative_pct=0.0,
            average_confidence=0.0,
        )

    overall_label = max(LABELS, key=lambda label: (distribution[label], -LABELS.index(label)))
    percentages = _percentages(distribution, total)
    average_confidence = sum(item.sentiment.score for item in classified_comments) / total
    return SentimentSummary(
        overall_label=overall_label,
        positive_pct=percentages["positive"],
        neutral_pct=percentages["neutral"],
        negative_pct=percentages["negative"],
        average_confidence=round(average_confidence, 4),
    )


def _percentages(
    distribution: dict[SentimentLabel, int],
    total: int,
) -> dict[SentimentLabel, float]:
    percentages = {label: round((distribution[label] / total) * 100, 1) for label in LABELS}
    diff = round(100.0 - sum(percentages.values()), 1)
    if diff:
        largest_label = max(LABELS, key=lambda label: (distribution[label], -LABELS.index(label)))
        percentages[largest_label] = round(percentages[largest_label] + diff, 1)
    return percentages


def _timeseries(classified_comments: list[ClassifiedComment]) -> list[SentimentTimeseriesPoint]:
    if not classified_comments:
        return []

    dates = [item.comment.published_at.astimezone(UTC).date() for item in classified_comments]
    start = min(dates)
    end = max(dates)
    weekly = (end - start).days > 90
    if weekly:
        start = _week_start(start)
        end = _week_start(end)

    bucket_counts: dict[date, dict[SentimentLabel, int]] = {}
    for item in classified_comments:
        item_date = item.comment.published_at.astimezone(UTC).date()
        bucket = _week_start(item_date) if weekly else item_date
        bucket_counts.setdefault(bucket, {label: 0 for label in LABELS})
        bucket_counts[bucket][item.sentiment.label] += 1

    step = timedelta(days=7 if weekly else 1)
    current = start
    points: list[SentimentTimeseriesPoint] = []
    while current <= end:
        counts = bucket_counts.get(current, {label: 0 for label in LABELS})
        points.append(
            SentimentTimeseriesPoint(
                date=current.isoformat(),
                positive=counts["positive"],
                neutral=counts["neutral"],
                negative=counts["negative"],
            )
        )
        current += step
    return points


def _week_start(value: date) -> date:
    return value - timedelta(days=value.weekday())


def _samples(classified_comments: list[ClassifiedComment]) -> SentimentSamples:
    grouped: dict[SentimentLabel, list[ClassifiedComment]] = {label: [] for label in LABELS}
    for item in classified_comments:
        grouped[item.sentiment.label].append(item)

    return SentimentSamples(
        positive=_sample_bucket(grouped["positive"]),
        neutral=_sample_bucket(grouped["neutral"]),
        negative=_sample_bucket(grouped["negative"]),
    )


def _sample_bucket(items: list[ClassifiedComment]) -> list[SampleComment]:
    sorted_items = sorted(
        items,
        key=lambda item: (item.comment.like_count, item.comment.published_at),
        reverse=True,
    )
    return [
        SampleComment(
            id=item.comment.id,
            text=_truncate(item.comment.text, 500),
            author=item.comment.author,
            published_at=item.comment.published_at,
            like_count=item.comment.like_count,
            confidence=item.sentiment.score,
        )
        for item in sorted_items[:5]
    ]


def _truncate(value: str, max_length: int) -> str:
    if len(value) <= max_length:
        return value
    return f"{value[: max_length - 1]}\u2026"
