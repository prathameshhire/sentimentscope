"""Keyword extraction for analyzed comments."""

from __future__ import annotations

import re

from app.schemas.common import KeywordScore

URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)
MENTION_PATTERN = re.compile(r"@\w+")
NUMERIC_PATTERN = re.compile(r"^\d+$")


def extract_keywords(comments: list[str], top_k: int = 15) -> list[KeywordScore]:
    """Extract normalized TF-IDF keyword scores from a comment bucket."""
    cleaned = [_clean_text(comment) for comment in comments]
    documents = [comment for comment in cleaned if comment]
    if not documents:
        return []

    scores = _tfidf_scores(documents, min_df=2 if len(documents) > 1 else 1)
    if not scores:
        scores = _tfidf_scores(documents, min_df=1, max_df=1.0)
    if not scores:
        return []

    filtered = {
        term: score
        for term, score in scores.items()
        if len(term) > 2 and not NUMERIC_PATTERN.fullmatch(term.replace(" ", ""))
    }
    top_terms = sorted(filtered.items(), key=lambda item: item[1], reverse=True)[:top_k]
    if not top_terms:
        return []

    max_score = max(score for _, score in top_terms) or 1.0
    return [
        KeywordScore(term=term, score=round(float(score / max_score), 4))
        for term, score in top_terms
    ]


def _clean_text(value: str) -> str:
    without_urls = URL_PATTERN.sub(" ", value)
    without_mentions = MENTION_PATTERN.sub(" ", without_urls)
    return " ".join(without_mentions.lower().split())


def _tfidf_scores(
    documents: list[str],
    min_df: int,
    max_df: float = 0.85,
) -> dict[str, float]:
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except ImportError:
        return _frequency_scores(documents)

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=min_df,
            max_df=max_df,
        )
        matrix = vectorizer.fit_transform(documents)
    except ValueError:
        return {}

    totals = matrix.sum(axis=0).A1
    terms = vectorizer.get_feature_names_out()
    return {str(term): float(score) for term, score in zip(terms, totals, strict=True)}


def _frequency_scores(documents: list[str]) -> dict[str, float]:
    counts: dict[str, float] = {}
    for document in documents:
        tokens = [token for token in re.findall(r"[a-z0-9_]+", document.lower()) if len(token) > 2]
        for token in tokens:
            counts[token] = counts.get(token, 0.0) + 1.0
        for first, second in zip(tokens, tokens[1:], strict=False):
            term = f"{first} {second}"
            counts[term] = counts.get(term, 0.0) + 1.0
    return counts
