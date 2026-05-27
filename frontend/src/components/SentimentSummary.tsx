import { Frown, Meh, Smile } from 'lucide-react';

import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { formatConfidence, formatPercent } from '@/lib/format';
import type { SentimentSummary as SentimentSummaryType } from '@/types/api';

interface SentimentSummaryProps {
  summary: SentimentSummaryType;
}

const stats = [
  { label: 'Positive', key: 'positive_pct', icon: Smile, tone: 'text-emerald-700' },
  { label: 'Neutral', key: 'neutral_pct', icon: Meh, tone: 'text-amber-700' },
  { label: 'Negative', key: 'negative_pct', icon: Frown, tone: 'text-rose-700' },
] as const;

export function SentimentSummary({ summary }: SentimentSummaryProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between gap-4">
        <div>
          <CardTitle>Sentiment summary</CardTitle>
          <p className="text-sm text-muted-foreground">
            Average confidence {formatConfidence(summary.average_confidence)}
          </p>
        </div>
        <Badge variant={summary.overall_label}>{summary.overall_label}</Badge>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3 sm:grid-cols-3">
          {stats.map((stat) => {
            const Icon = stat.icon;
            return (
              <div key={stat.key} className="rounded-md border bg-background p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">{stat.label}</span>
                  <Icon aria-hidden className={`h-5 w-5 ${stat.tone}`} />
                </div>
                <p className="mt-3 text-3xl font-semibold">{formatPercent(summary[stat.key])}</p>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
