import type { AnalyzeResponse, ApiErrorBody, ApiErrorCode } from '@/types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
const ANALYZE_TIMEOUT_MS = 95_000;

export class ApiError extends Error {
  code: ApiErrorCode;

  constructor(code: ApiErrorCode, message: string) {
    super(message);
    this.name = 'ApiError';
    this.code = code;
  }
}

export async function analyzeVideo(
  url: string,
  maxComments?: number,
): Promise<AnalyzeResponse> {
  const controller = new globalThis.AbortController();
  const timeoutId = globalThis.setTimeout(() => controller.abort(), ANALYZE_TIMEOUT_MS);
  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url, max_comments: maxComments }),
      signal: controller.signal,
    });
  } catch (error) {
    if (error instanceof globalThis.DOMException && error.name === 'AbortError') {
      throw new ApiError('youtube_api_error', 'YouTube took too long to respond.');
    }
    throw new ApiError('internal_error', 'Something went wrong while analyzing this video.');
  } finally {
    globalThis.clearTimeout(timeoutId);
  }

  if (!response.ok) {
    throw await parseApiError(response);
  }

  return (await response.json()) as AnalyzeResponse;
}

async function parseApiError(response: Response): Promise<ApiError> {
  try {
    const body = (await response.json()) as ApiErrorBody;
    return new ApiError(body.error.code, body.error.message);
  } catch {
    return new ApiError('internal_error', 'Something went wrong while analyzing this video.');
  }
}
