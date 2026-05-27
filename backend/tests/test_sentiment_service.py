"""Tests for sentiment service label handling."""

from __future__ import annotations

import os

import pytest

from app.services.sentiment import SentimentService, _normalize_label


class DummyRow:
    """Tiny row object that mimics a torch tensor row for unit tests."""

    def tolist(self) -> list[float]:
        """Return probability scores."""
        return [0.1, 0.2, 0.7]


def test_normalize_label_handles_default_model_labels() -> None:
    """Map CardiffNLP LABEL_* outputs into API labels."""
    assert _normalize_label("LABEL_0") == "negative"
    assert _normalize_label("LABEL_1") == "neutral"
    assert _normalize_label("LABEL_2") == "positive"


def test_scores_from_row_uses_normalized_labels() -> None:
    """Return full distribution keyed by stable API labels."""
    service = object.__new__(SentimentService)
    service._id_to_label = {0: "negative", 1: "neutral", 2: "positive"}

    scores = service._scores_from_row(DummyRow())

    assert scores == {"negative": 0.1, "neutral": 0.2, "positive": 0.7}


@pytest.mark.slow
@pytest.mark.skipif(
    os.getenv("RUN_SLOW_MODEL_TESTS") != "1",
    reason="Set RUN_SLOW_MODEL_TESTS=1 to download and run the real model.",
)
def test_real_model_classifies_short_inputs() -> None:
    """Smoke test the real transformer model on three short examples."""
    pytest.importorskip("torch")
    pytest.importorskip("transformers")
    service = SentimentService("cardiffnlp/twitter-roberta-base-sentiment-latest")

    results = service.classify_batch(["I love this", "It is okay", "This is awful"])

    assert [result.label for result in results] == ["positive", "neutral", "negative"]
