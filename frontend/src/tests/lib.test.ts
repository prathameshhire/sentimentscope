import { describe, expect, it, vi } from 'vitest';

import { analyzeVideo, ApiError } from '@/lib/api';
import { formatConfidence, formatNumber, formatPercent } from '@/lib/format';
import { extractVideoId } from '@/lib/utils';

describe('format helpers', () => {
  it('formats numbers, percentages, and confidence values', () => {
    expect(formatNumber(12500)).toBe('13K');
    expect(formatPercent(33.333)).toBe('33.3%');
    expect(formatConfidence(0.876)).toBe('88%');
  });
});

describe('extractVideoId', () => {
  it('extracts IDs from supported client-side forms', () => {
    expect(extractVideoId('abcDEF123_4')).toBe('abcDEF123_4');
    expect(extractVideoId('https://youtu.be/abcDEF123_4')).toBe('abcDEF123_4');
    expect(extractVideoId('https://www.youtube.com/shorts/abcDEF123_4')).toBe(
      'abcDEF123_4',
    );
  });
});

describe('analyzeVideo', () => {
  it('parses stable API errors', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(
        JSON.stringify({
          error: { code: 'comments_disabled', message: 'Comments are disabled.' },
        }),
        { status: 422, headers: { 'Content-Type': 'application/json' } },
      ),
    );

    await expect(analyzeVideo('abcDEF123_4')).rejects.toMatchObject(
      new ApiError('comments_disabled', 'Comments are disabled.'),
    );
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/api/v1/analyze'),
      expect.objectContaining({ method: 'POST' }),
    );
    fetchMock.mockRestore();
  });

  it('turns a stalled request into a stable API error', async () => {
    vi.useFakeTimers();
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(
      (_input, init) =>
        new Promise<Response>((_resolve, reject) => {
          init?.signal?.addEventListener('abort', () => {
            reject(new globalThis.DOMException('Aborted', 'AbortError'));
          });
        }),
    );

    const promise = expect(analyzeVideo('abcDEF123_4')).rejects.toMatchObject(
      new ApiError('youtube_api_error', 'YouTube took too long to respond.'),
    );
    await vi.advanceTimersByTimeAsync(95_000);
    await promise;
    fetchMock.mockRestore();
    vi.useRealTimers();
  });
});
