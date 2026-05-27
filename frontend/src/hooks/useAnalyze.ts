import { useQuery } from '@tanstack/react-query';

import { analyzeVideo } from '@/lib/api';

export function useAnalyze(url: string, maxComments?: number) {
  return useQuery({
    queryKey: ['analyze', url, maxComments],
    queryFn: () => analyzeVideo(url, maxComments),
    enabled: Boolean(url),
    retry: false,
    staleTime: 1000 * 60 * 60,
  });
}
