# Training Pipeline

Training a custom model is intentionally out of scope for SentimentScope v1. The app uses
`cardiffnlp/twitter-roberta-base-sentiment-latest` by default and can later be pointed at a
fine-tuned local artifact with `MODEL_NAME=/app/training/artifacts/<run_name>`.

When implemented, the training flow should accept CSV files with `text,label` columns, where
`label` is `0`, `1`, or `2` for negative, neutral, or positive sentiment.
