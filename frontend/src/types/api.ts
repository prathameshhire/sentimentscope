export interface AnalyzeRequest {
  url: string;
  max_comments?: number;
}

export interface AnalyzeResponse {
  video: VideoMetadata;
  analyzed_at: string;
  cached: boolean;
  comments_analyzed: number;
  comments_skipped: number;
  summary: SentimentSummary;
  distribution: SentimentDistribution;
  timeseries: SentimentTimeseriesPoint[];
  keywords: KeywordGroups;
  samples: SentimentSamples;
}

export interface VideoMetadata {
  id: string;
  title: string;
  channel_title: string;
  thumbnail_url: string;
  view_count: number;
  comment_count: number;
  published_at: string;
}

export interface SentimentSummary {
  overall_label: SentimentLabel;
  positive_pct: number;
  neutral_pct: number;
  negative_pct: number;
  average_confidence: number;
}

export interface SentimentDistribution {
  positive: number;
  neutral: number;
  negative: number;
}

export interface SentimentTimeseriesPoint {
  date: string;
  positive: number;
  neutral: number;
  negative: number;
}

export interface KeywordGroups {
  overall: KeywordScore[];
  positive: KeywordScore[];
  neutral: KeywordScore[];
  negative: KeywordScore[];
}

export interface KeywordScore {
  term: string;
  score: number;
}

export interface SentimentSamples {
  positive: SampleComment[];
  neutral: SampleComment[];
  negative: SampleComment[];
}

export interface SampleComment {
  id: string;
  text: string;
  author: string;
  published_at: string;
  like_count: number;
  confidence: number;
}

export type SentimentLabel = 'positive' | 'neutral' | 'negative';

export interface ApiErrorBody {
  error: {
    code: ApiErrorCode;
    message: string;
  };
}

export type ApiErrorCode =
  | 'invalid_url'
  | 'video_not_found'
  | 'comments_disabled'
  | 'quota_exceeded'
  | 'youtube_api_error'
  | 'internal_error';
