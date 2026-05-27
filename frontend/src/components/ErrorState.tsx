import { AlertTriangle, CircleOff, KeyRound, Link2Off, RefreshCcw, ServerCrash } from 'lucide-react';

import { ApiError } from '@/lib/api';
import type { ApiErrorCode } from '@/types/api';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';

interface ErrorStateProps {
  error: unknown;
  onRetry?: () => void;
}

const copy: Record<ApiErrorCode, { title: string; message: string; icon: typeof AlertTriangle }> = {
  invalid_url: {
    title: 'Invalid YouTube link',
    message: 'Check the video URL or paste the 11-character video ID.',
    icon: Link2Off,
  },
  video_not_found: {
    title: 'Video not found',
    message: 'The video may be private, deleted, or unavailable to the YouTube Data API.',
    icon: CircleOff,
  },
  comments_disabled: {
    title: 'Comments are unavailable',
    message: 'This video does not expose comments for analysis.',
    icon: CircleOff,
  },
  quota_exceeded: {
    title: 'YouTube quota exceeded',
    message: 'The configured API key has run out of daily quota.',
    icon: KeyRound,
  },
  youtube_api_error: {
    title: 'YouTube request failed',
    message: 'YouTube could not complete the request. Try another video or retry shortly.',
    icon: AlertTriangle,
  },
  internal_error: {
    title: 'Analysis failed',
    message: 'Something went wrong while preparing this analysis.',
    icon: ServerCrash,
  },
};

export function ErrorState({ error, onRetry }: ErrorStateProps) {
  const code = error instanceof ApiError ? error.code : 'internal_error';
  const details = copy[code];
  const Icon = details.icon;

  return (
    <Alert className="border-destructive/30 bg-rose-50">
      <div className="flex gap-3">
        <Icon aria-hidden className="mt-0.5 h-5 w-5 shrink-0 text-destructive" />
        <div className="min-w-0">
          <AlertTitle>{details.title}</AlertTitle>
          <AlertDescription>{details.message}</AlertDescription>
          {onRetry ? (
            <Button className="mt-4" type="button" variant="outline" onClick={onRetry}>
              <RefreshCcw aria-hidden className="h-4 w-4" />
              Retry
            </Button>
          ) : null}
        </div>
      </div>
    </Alert>
  );
}
