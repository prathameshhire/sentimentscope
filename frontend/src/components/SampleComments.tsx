import { useState } from 'react';
import { ThumbsUp } from 'lucide-react';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { formatConfidence, formatDate, formatNumber } from '@/lib/format';
import type { SentimentLabel, SentimentSamples } from '@/types/api';

interface SampleCommentsProps {
  samples: SentimentSamples;
}

const labels: SentimentLabel[] = ['positive', 'neutral', 'negative'];

export function SampleComments({ samples }: SampleCommentsProps) {
  const [active, setActive] = useState<SentimentLabel>('positive');

  return (
    <Card>
      <CardHeader>
        <CardTitle>Sample comments</CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs value={active} onValueChange={(value) => setActive(value as SentimentLabel)}>
          <TabsList className="flex w-full flex-wrap justify-start">
            {labels.map((label) => (
              <TabsTrigger key={label} value={label}>
                {label}
              </TabsTrigger>
            ))}
          </TabsList>
          {labels.map((label) => (
            <TabsContent key={label} value={label}>
              <div className="space-y-3">
                {samples[label].length ? (
                  samples[label].map((comment) => (
                    <article key={comment.id} className="rounded-md border bg-background p-4">
                      <p className="break-words text-sm leading-6">{comment.text}</p>
                      <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                        <span>{comment.author}</span>
                        <span>{formatDate(comment.published_at)}</span>
                        <span className="flex items-center gap-1">
                          <ThumbsUp aria-hidden className="h-3.5 w-3.5" />
                          {formatNumber(comment.like_count)}
                        </span>
                        <span>{formatConfidence(comment.confidence)} confidence</span>
                      </div>
                    </article>
                  ))
                ) : (
                  <p className="text-sm text-muted-foreground">No sample comments found.</p>
                )}
              </div>
            </TabsContent>
          ))}
        </Tabs>
      </CardContent>
    </Card>
  );
}
