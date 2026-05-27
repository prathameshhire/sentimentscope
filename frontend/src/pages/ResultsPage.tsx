import { useLocation, useNavigate, useParams } from 'react-router-dom';

import { AnalyzeForm } from '@/components/AnalyzeForm';
import { ErrorState } from '@/components/ErrorState';
import { KeywordCloud } from '@/components/KeywordCloud';
import { LoadingState } from '@/components/LoadingState';
import { SampleComments } from '@/components/SampleComments';
import { SentimentDistribution } from '@/components/SentimentDistribution';
import { SentimentOverTime } from '@/components/SentimentOverTime';
import { SentimentSummary } from '@/components/SentimentSummary';
import { VideoHeader } from '@/components/VideoHeader';
import { useAnalyze } from '@/hooks/useAnalyze';
import { extractVideoId } from '@/lib/utils';

interface AnalyzeLocationState {
  url?: string;
  maxComments?: number;
}

export function ResultsPage() {
  const { videoId = '' } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const state = (location.state ?? {}) as AnalyzeLocationState;
  const queryUrl = state.url ?? videoId;
  const maxComments = state.maxComments ?? 50;
  const analysis = useAnalyze(queryUrl, maxComments);

  function handleAnalyze(url: string, comments: number) {
    const nextVideoId = extractVideoId(url);
    if (!nextVideoId) {
      return;
    }
    navigate(`/results/${nextVideoId}`, { state: { url, maxComments: comments } });
  }

  return (
    <div className="space-y-6">
      <AnalyzeForm isSubmitting={analysis.isFetching} onSubmit={handleAnalyze} />
      {analysis.isLoading ? <LoadingState /> : null}
      {analysis.isError ? <ErrorState error={analysis.error} onRetry={() => analysis.refetch()} /> : null}
      {analysis.data ? (
        <div className="space-y-6">
          <VideoHeader result={analysis.data} />
          <SentimentSummary summary={analysis.data.summary} />
          <div className="grid gap-6 lg:grid-cols-2">
            <SentimentDistribution distribution={analysis.data.distribution} />
            <SentimentOverTime points={analysis.data.timeseries} />
            <KeywordCloud keywords={analysis.data.keywords} />
            <SampleComments samples={analysis.data.samples} />
          </div>
        </div>
      ) : null}
    </div>
  );
}
