"""Video analysis endpoint."""

from __future__ import annotations

import asyncio
from collections import defaultdict

from fastapi import APIRouter, Depends

from app.api.deps import (
    get_analysis_cache,
    get_sentiment_service,
    get_settings_dep,
    get_youtube_service,
)
from app.config import Settings
from app.core.errors import YouTubeApiError
from app.schemas.analyze import (
    AnalyzeRequest,
    AnalyzeResponse,
    ClassifiedComment,
    KeywordGroups,
)
from app.schemas.common import SentimentLabel
from app.services.aggregate import build_analysis_response
from app.services.cache import AnalysisCache
from app.services.keywords import extract_keywords
from app.services.sentiment import SentimentService
from app.services.youtube import YouTubeService
from app.utils.url_parsing import extract_video_id

router = APIRouter(prefix="/analyze", tags=["analysis"])


@router.post("", response_model=AnalyzeResponse)
async def analyze_video(
    payload: AnalyzeRequest,
    settings: Settings = Depends(get_settings_dep),
    youtube_service: YouTubeService = Depends(get_youtube_service),
    sentiment_service: SentimentService = Depends(get_sentiment_service),
    analysis_cache: AnalysisCache = Depends(get_analysis_cache),
) -> AnalyzeResponse:
    """Analyze the sentiment of comments on a YouTube video."""
    video_id = extract_video_id(payload.url)
    cached = analysis_cache.get(video_id)
    if cached is not None:
        return cached.model_copy(update={"cached": True})

    max_comments = min(payload.max_comments or settings.max_comments, settings.max_comments)
    try:
        metadata, comments = await asyncio.wait_for(
            asyncio.gather(
                youtube_service.get_video_metadata(video_id),
                youtube_service.fetch_comments(
                    video_id,
                    max_comments=max_comments,
                    per_page=settings.comments_per_page,
                ),
            ),
            timeout=settings.analysis_timeout_seconds,
        )
    except TimeoutError as exc:
        raise YouTubeApiError("YouTube took too long to respond. Try again shortly.") from exc

    clean_comments = [(comment, _clean_comment_text(comment.text)) for comment in comments]
    skipped = len([text for _, text in clean_comments if not text])
    usable = [(comment, text) for comment, text in clean_comments if text]
    results = await asyncio.to_thread(
        sentiment_service.classify_batch,
        [text for _, text in usable],
    )

    classified = [
        ClassifiedComment(
            comment=comment.model_copy(update={"text": text}),
            sentiment=result,
        )
        for (comment, text), result in zip(usable, results, strict=True)
    ]
    keywords = _keyword_groups(classified)
    response = build_analysis_response(
        video=metadata,
        classified_comments=classified,
        comments_skipped=skipped,
        keywords=keywords,
        cached=False,
    )
    analysis_cache.set(video_id, response)
    return response


def _clean_comment_text(text: str) -> str:
    return " ".join(text.split())


def _keyword_groups(classified: list[ClassifiedComment]) -> KeywordGroups:
    grouped: dict[SentimentLabel, list[str]] = defaultdict(list)
    all_texts: list[str] = []
    for item in classified:
        grouped[item.sentiment.label].append(item.comment.text)
        all_texts.append(item.comment.text)

    return KeywordGroups(
        overall=extract_keywords(all_texts),
        positive=extract_keywords(grouped["positive"]),
        neutral=extract_keywords(grouped["neutral"]),
        negative=extract_keywords(grouped["negative"]),
    )
