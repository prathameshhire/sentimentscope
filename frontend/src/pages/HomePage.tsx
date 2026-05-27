import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { AnalyzeForm } from '@/components/AnalyzeForm';
import { extractVideoId } from '@/lib/utils';

export function HomePage() {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleAnalyze(url: string, maxComments: number) {
    const videoId = extractVideoId(url);
    if (!videoId) {
      return;
    }
    setIsSubmitting(true);
    navigate(`/results/${videoId}`, { state: { url, maxComments } });
  }

  return (
    <section className="grid min-h-[calc(100vh-8rem)] content-center gap-6">
      <div className="max-w-3xl">
        <p className="mb-2 text-sm font-medium uppercase text-primary">
          YouTube comment sentiment
        </p>
        <h1 className="text-4xl font-semibold leading-tight md:text-5xl">SentimentScope</h1>
        <p className="mt-3 max-w-2xl text-base text-muted-foreground md:text-lg">
          Paste a public YouTube video and turn the comment thread into sentiment, keywords, and
          sample reactions.
        </p>
      </div>
      <AnalyzeForm isSubmitting={isSubmitting} onSubmit={handleAnalyze} />
    </section>
  );
}
