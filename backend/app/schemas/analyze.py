"""Schemas for the analyze endpoint and sentiment aggregation."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import KeywordScore, SentimentLabel


class AnalyzeRequest(BaseModel):
    """Request body for video analysis."""

    url: str = Field(min_length=1)
    max_comments: int | None = Field(default=None, ge=1)


class VideoMetadata(BaseModel):
    """Basic metadata for a YouTube video."""

    id: str
    title: str
    channel_title: str
    thumbnail_url: str
    view_count: int = Field(ge=0)
    comment_count: int = Field(ge=0)
    published_at: datetime


class Comment(BaseModel):
    """A normalized YouTube comment."""

    id: str
    text: str
    author: str
    published_at: datetime
    like_count: int = Field(ge=0)
    reply_count: int = Field(ge=0)


class SentimentResult(BaseModel):
    """Classifier output for one comment."""

    label: SentimentLabel
    score: float = Field(ge=0, le=1)
    scores: dict[SentimentLabel, float]


class ClassifiedComment(BaseModel):
    """A comment paired with its classifier output."""

    comment: Comment
    sentiment: SentimentResult


class SentimentSummary(BaseModel):
    """Overall sentiment rollup."""

    overall_label: SentimentLabel
    positive_pct: float = Field(ge=0, le=100)
    neutral_pct: float = Field(ge=0, le=100)
    negative_pct: float = Field(ge=0, le=100)
    average_confidence: float = Field(ge=0, le=1)


class SentimentDistribution(BaseModel):
    """Sentiment count totals."""

    positive: int = Field(ge=0)
    neutral: int = Field(ge=0)
    negative: int = Field(ge=0)


class SentimentTimeseriesPoint(BaseModel):
    """Sentiment counts for a date bucket."""

    date: str
    positive: int = Field(ge=0)
    neutral: int = Field(ge=0)
    negative: int = Field(ge=0)


class KeywordGroups(BaseModel):
    """Keyword scores grouped by sentiment bucket."""

    overall: list[KeywordScore]
    positive: list[KeywordScore]
    neutral: list[KeywordScore]
    negative: list[KeywordScore]


class SampleComment(BaseModel):
    """Representative comment shown in a sentiment bucket."""

    id: str
    text: str
    author: str
    published_at: datetime
    like_count: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)


class SentimentSamples(BaseModel):
    """Representative comments grouped by sentiment."""

    positive: list[SampleComment]
    neutral: list[SampleComment]
    negative: list[SampleComment]


class AnalyzeResponse(BaseModel):
    """Complete video sentiment analysis response."""

    video: VideoMetadata
    analyzed_at: datetime
    cached: bool
    comments_analyzed: int = Field(ge=0)
    comments_skipped: int = Field(ge=0)
    summary: SentimentSummary
    distribution: SentimentDistribution
    timeseries: list[SentimentTimeseriesPoint]
    keywords: KeywordGroups
    samples: SentimentSamples
