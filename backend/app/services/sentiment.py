"""Sentiment inference using HuggingFace transformers."""

from __future__ import annotations

import logging
from typing import Any

from app.schemas.analyze import SentimentResult
from app.schemas.common import SentimentLabel

logger = logging.getLogger(__name__)

MODEL_LABEL_MAP: dict[str, SentimentLabel] = {
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive",
    "NEGATIVE": "negative",
    "NEUTRAL": "neutral",
    "POSITIVE": "positive",
}
ORDERED_LABELS: tuple[SentimentLabel, SentimentLabel, SentimentLabel] = (
    "negative",
    "neutral",
    "positive",
)


class SentimentService:
    """Classify text as positive, neutral, or negative."""

    def __init__(self, model_name: str) -> None:
        """Load tokenizer and model once for reuse across requests."""
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(model_name)
        self._model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self._model.to(self._device)
        self._model.eval()
        self._id_to_label = {
            int(key): _normalize_label(str(value))
            for key, value in self._model.config.id2label.items()
        }
        logger.info("Loaded sentiment model %s on %s", model_name, self._device)

    def classify_batch(
        self,
        texts: list[str],
        batch_size: int = 32,
    ) -> list[SentimentResult]:
        """Classify a batch of comment texts."""
        if not texts:
            return []

        results: list[SentimentResult] = []
        max_length = self._max_input_length()
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            encoded = self._tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            )
            encoded = {key: value.to(self._device) for key, value in encoded.items()}
            with self._torch.inference_mode():
                logits = self._model(**encoded).logits
                probabilities = self._torch.softmax(logits, dim=-1).detach().cpu()

            for row in probabilities:
                scores = self._scores_from_row(row)
                label = max(scores, key=scores.__getitem__)
                results.append(
                    SentimentResult(
                        label=label,
                        score=round(float(scores[label]), 6),
                        scores=scores,
                    )
                )
        return results

    def _scores_from_row(self, row: Any) -> dict[SentimentLabel, float]:
        scores: dict[SentimentLabel, float] = {
            "positive": 0.0,
            "neutral": 0.0,
            "negative": 0.0,
        }
        for index, raw_score in enumerate(row.tolist()):
            label = self._id_to_label.get(index, ORDERED_LABELS[index])
            scores[label] = round(float(raw_score), 6)
        return scores

    def _max_input_length(self) -> int:
        raw_length = int(getattr(self._tokenizer, "model_max_length", 512) or 512)
        if raw_length > 4096:
            raw_length = int(getattr(self._model.config, "max_position_embeddings", 512) or 512)
        return min(raw_length, 512)


def _normalize_label(label: str) -> SentimentLabel:
    mapped = MODEL_LABEL_MAP.get(label.upper())
    if mapped:
        return mapped
    lowered = label.lower()
    if "positive" in lowered:
        return "positive"
    if "neutral" in lowered:
        return "neutral"
    if "negative" in lowered:
        return "negative"
    return "neutral"
