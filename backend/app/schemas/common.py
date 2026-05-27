"""Shared schema types."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SentimentLabel = Literal["positive", "neutral", "negative"]


class ErrorDetail(BaseModel):
    """Public API error details."""

    code: str
    message: str


class ApiErrorBody(BaseModel):
    """Public API error response body."""

    error: ErrorDetail


class KeywordScore(BaseModel):
    """A keyword and its normalized relevance score."""

    term: str
    score: float = Field(ge=0, le=1)
