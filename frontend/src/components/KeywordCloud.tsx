import { useState } from 'react';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import type { KeywordGroups, SentimentLabel } from '@/types/api';

interface KeywordCloudProps {
  keywords: KeywordGroups;
}

const tabs: Array<{ value: keyof KeywordGroups; label: string }> = [
  { value: 'overall', label: 'Overall' },
  { value: 'positive', label: 'Positive' },
  { value: 'neutral', label: 'Neutral' },
  { value: 'negative', label: 'Negative' },
];

export function KeywordCloud({ keywords }: KeywordCloudProps) {
  const [active, setActive] = useState<keyof KeywordGroups>('overall');

  return (
    <Card>
      <CardHeader>
        <CardTitle>Keywords</CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs value={active} onValueChange={(value) => setActive(value as keyof KeywordGroups)}>
          <TabsList className="flex w-full flex-wrap justify-start">
            {tabs.map((tab) => (
              <TabsTrigger key={tab.value} value={tab.value}>
                {tab.label}
              </TabsTrigger>
            ))}
          </TabsList>
          {tabs.map((tab) => (
            <TabsContent key={tab.value} value={tab.value}>
              <div className="flex min-h-28 flex-wrap content-start gap-2">
                {keywords[tab.value].length ? (
                  keywords[tab.value].map((keyword) => (
                    <span
                      key={keyword.term}
                      className={`rounded-md px-3 py-1.5 font-medium ${toneFor(tab.value)}`}
                      style={{ fontSize: `${0.78 + keyword.score * 0.32}rem` }}
                    >
                      {keyword.term}
                    </span>
                  ))
                ) : (
                  <p className="text-sm text-muted-foreground">No keywords found.</p>
                )}
              </div>
            </TabsContent>
          ))}
        </Tabs>
      </CardContent>
    </Card>
  );
}

function toneFor(label: keyof KeywordGroups): string {
  const sentiment = label as SentimentLabel | 'overall';
  if (sentiment === 'positive') {
    return 'bg-emerald-100 text-emerald-800';
  }
  if (sentiment === 'neutral') {
    return 'bg-amber-100 text-amber-800';
  }
  if (sentiment === 'negative') {
    return 'bg-rose-100 text-rose-800';
  }
  return 'bg-teal-100 text-teal-800';
}
