# SentimentScope

SentimentScope is a full-stack YouTube comment sentiment dashboard. Paste a public
YouTube URL or video ID, fetch the comment thread, classify each comment with a
transformer model, and explore the results through charts, keywords, and sample
comments.

![SentimentScope dashboard](docs/screenshot.png)

## Features

- Analyze public YouTube videos from a full URL or bare 11-character video ID.
- Fetch video metadata and configurable batches of top-level comments.
- Classify comments as positive, neutral, or negative with confidence scores.
- Show overall sentiment, distribution, sentiment over time, keyword groups, and
  representative comments.
- Cache completed analyses for 24 hours to reduce YouTube quota usage.
- Handle common API states: invalid URL, video not found, comments disabled,
  quota exceeded, YouTube API failure, and internal errors.
- Run locally with Docker Compose or with separate Python and Node processes.

## Tech Stack

Backend:

- Python 3.11
- FastAPI and uvicorn
- Pydantic v2 and pydantic-settings
- google-api-python-client
- Hugging Face transformers and PyTorch
- scikit-learn TF-IDF keywords
- diskcache
- pytest, ruff, and mypy

Frontend:

- React 18
- TypeScript
- Vite
- Tailwind CSS
- TanStack React Query
- React Router
- Recharts
- lucide-react
- Vitest and Testing Library

Infrastructure:

- Docker and Docker Compose for local development
- Local persistent cache under `data/`

## Architecture

```text
React dashboard
  |
  | POST /api/v1/analyze
  v
FastAPI backend
  |-- Parse and validate YouTube URL/video ID
  |-- Fetch metadata and comments from YouTube Data API v3
  |-- Classify comments with a Hugging Face sentiment model
  |-- Extract TF-IDF keywords by sentiment bucket
  |-- Cache complete analysis responses with diskcache
  v
AnalyzeResponse JSON
```

## Requirements

- Docker Desktop, recommended for the easiest local setup
- YouTube Data API v3 API key
- For non-Docker setup:
  - Python 3.11
  - Node.js 20+
  - npm

The backend is intentionally pinned to Python 3.11 because the ML dependency
stack is much more reliable there than on newer Python versions.

## YouTube API Key

This app only reads public YouTube data, so a normal API key is enough. OAuth is
not needed.

1. Open the Google Cloud Console.
2. Create or select a project.
3. Enable `YouTube Data API v3`.
4. Go to `APIs & Services > Credentials`.
5. Choose `Create credentials > API key`.
6. Restrict the key to `YouTube Data API v3` before deploying.
7. Put it in `backend/.env` as `YOUTUBE_API_KEY=...`.

Never put the YouTube API key in the frontend or in a `VITE_` environment
variable.

## Environment Files

Create these files from the examples:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Backend variables:

| Variable | Purpose | Default |
| --- | --- | --- |
| `YOUTUBE_API_KEY` | Server-side YouTube Data API key | required |
| `MODEL_NAME` | Hugging Face sentiment model | `cardiffnlp/twitter-roberta-base-sentiment-latest` |
| `MAX_COMMENTS` | Server-side comment cap | `500` |
| `COMMENTS_PER_PAGE` | YouTube API page size | `100` |
| `CACHE_DIR` | diskcache path | `./data/cache` |
| `CACHE_TTL_SECONDS` | Analysis cache lifetime | `86400` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173` |
| `REQUEST_TIMEOUT_SECONDS` | Per-request YouTube client timeout | `30.0` |

Frontend variables:

| Variable | Purpose | Local value |
| --- | --- | --- |
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000` |

## Run With Docker

From the repo root:

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:5173`
- Backend health: `http://localhost:8000/api/v1/health`
- API docs: `http://localhost:8000/docs`

Stop everything:

```bash
docker compose down
```

## Run Without Docker

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```bash
cd frontend
npm.cmd install
copy .env.example .env
npm.cmd run dev
```

On Windows PowerShell, use `npm.cmd` if running `npm` directly is blocked by
script execution policy.

## API

### `GET /api/v1/health`

Returns backend status, configured model name, and app version.

### `POST /api/v1/analyze`

Request:

```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "max_comments": 50
}
```

Response shape:

```ts
interface AnalyzeResponse {
  video: VideoMetadata;
  analyzed_at: string;
  cached: boolean;
  comments_analyzed: number;
  comments_skipped: number;
  summary: SentimentSummary;
  distribution: SentimentDistribution;
  timeseries: SentimentTimeseriesPoint[];
  keywords: KeywordGroups;
  samples: SentimentSamples;
}
```

Stable error response:

```json
{
  "error": {
    "code": "comments_disabled",
    "message": "Comments are disabled for this video."
  }
}
```

Supported error codes:

- `invalid_url`
- `video_not_found`
- `comments_disabled`
- `quota_exceeded`
- `youtube_api_error`
- `internal_error`

## Comment Limits

The UI defaults to 50 comments and currently allows up to 500. The backend also
defaults to `MAX_COMMENTS=500`. The settings object permits raising the backend
limit up to 5000, but larger analyses will be slower and can burn through API
quota faster.

## Testing

Backend:

```bash
cd backend
ruff check app tests
mypy app
pytest -q -m "not slow"
```

Frontend:

```bash
cd frontend
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run test -- --run
```

Docker smoke test:

```bash
docker compose up --build
```

Then analyze a public YouTube URL from the dashboard.

## Deployment Notes

A simple production setup is:

- Backend: deploy `backend/` as a Docker web service.
- Frontend: deploy `frontend/` as a static Vite site.
- Set `YOUTUBE_API_KEY` only on the backend host.
- Set backend `CORS_ORIGINS` to the deployed frontend URL.
- Set frontend `VITE_API_BASE_URL` to the deployed backend URL.

The current `docker-compose.yml` is optimized for local development with
hot-reload volumes. For production, remove dev volumes and reload commands, and
serve the built frontend as static assets.

Because `/api/v1/analyze` consumes YouTube quota, add rate limiting or basic auth
before sharing a public deployment widely.

## Security

- `.env` files are ignored by Git.
- Do not commit API keys or local cache contents.
- Restrict the YouTube API key to YouTube Data API v3 in Google Cloud.
- Rotate the key if it is ever pasted into chat, committed, or exposed in logs.
- Keep the key server-side; the frontend should only know the backend URL.

## Project Structure

```text
sentimentscope/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- schemas/
|   |   |-- services/
|   |   `-- utils/
|   |-- tests/
|   |-- training/
|   |-- Dockerfile
|   |-- pyproject.toml
|   |-- requirements.txt
|   `-- requirements-dev.txt
|-- frontend/
|   |-- public/
|   |-- src/
|   |   |-- components/
|   |   |-- hooks/
|   |   |-- lib/
|   |   |-- pages/
|   |   |-- tests/
|   |   `-- types/
|   |-- Dockerfile
|   |-- package.json
|   `-- vite.config.ts
|-- data/
|   `-- .gitkeep
|-- docs/
|   `-- screenshot.png
|-- docker-compose.yml
|-- Makefile
`-- README.md
```

## Roadmap

- Compare multiple videos.
- Server-Sent Events for progress updates.
- Export analysis as PDF.
- Saved analysis history.
- Multi-language sentiment support.
- Toxicity or moderation signals.

## License

MIT
