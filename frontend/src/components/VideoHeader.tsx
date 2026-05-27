import { CalendarDays, Eye, MessageSquare, RefreshCw, UserRound } from 'lucide-react';

import { Badge } from '@/components/ui/badge';
import { Card } from '@/components/ui/card';
import { formatDate, formatNumber } from '@/lib/format';
import type { AnalyzeResponse } from '@/types/api';

interface VideoHeaderProps {
  result: AnalyzeResponse;
}

export function VideoHeader({ result }: VideoHeaderProps) {
  return (
    <Card className="overflow-hidden">
      <div className="grid gap-4 p-4 md:grid-cols-[14rem_1fr]">
        <img
          src={result.video.thumbnail_url}
          alt=""
          className="aspect-video w-full rounded-md object-cover"
        />
        <div className="min-w-0">
          <div className="mb-3 flex flex-wrap gap-2">
            <Badge variant="outline">{result.video.id}</Badge>
            {result.cached ? (
              <Badge>
                <RefreshCw aria-hidden className="mr-1 h-3 w-3" />
                Cached
              </Badge>
            ) : null}
            <Badge variant="outline">{result.comments_analyzed} analyzed</Badge>
          </div>
          <h1 className="break-words text-2xl font-semibold md:text-3xl">{result.video.title}</h1>
          <div className="mt-3 grid gap-2 text-sm text-muted-foreground sm:grid-cols-2 lg:grid-cols-4">
            <span className="flex items-center gap-2">
              <UserRound aria-hidden className="h-4 w-4" />
              {result.video.channel_title}
            </span>
            <span className="flex items-center gap-2">
              <Eye aria-hidden className="h-4 w-4" />
              {formatNumber(result.video.view_count)} views
            </span>
            <span className="flex items-center gap-2">
              <MessageSquare aria-hidden className="h-4 w-4" />
              {formatNumber(result.video.comment_count)} comments
            </span>
            <span className="flex items-center gap-2">
              <CalendarDays aria-hidden className="h-4 w-4" />
              {formatDate(result.video.published_at)}
            </span>
          </div>
        </div>
      </div>
    </Card>
  );
}
