import { FormEvent, useState } from 'react';
import { Loader2, Search } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { extractVideoId } from '@/lib/utils';

interface AnalyzeFormProps {
  isSubmitting?: boolean;
  onSubmit: (url: string, maxComments: number) => void;
}

export function AnalyzeForm({ isSubmitting = false, onSubmit }: AnalyzeFormProps) {
  const [url, setUrl] = useState('');
  const [maxComments, setMaxComments] = useState(50);
  const [error, setError] = useState('');

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!extractVideoId(url)) {
      setError('Enter a valid YouTube URL or 11-character video ID.');
      return;
    }
    setError('');
    onSubmit(url.trim(), maxComments);
  }

  return (
    <form
      className="rounded-md border bg-card p-4 shadow-sm md:p-5"
      onSubmit={handleSubmit}
      noValidate
    >
      <div className="grid gap-3 md:grid-cols-[1fr_8rem_auto]">
        <div>
          <label htmlFor="youtube-url" className="mb-1 block text-sm font-medium">
            YouTube URL
          </label>
          <Input
            id="youtube-url"
            value={url}
            placeholder="https://www.youtube.com/watch?v=..."
            aria-invalid={Boolean(error)}
            onChange={(event) => setUrl(event.target.value)}
          />
        </div>
        <div>
          <label htmlFor="max-comments" className="mb-1 block text-sm font-medium">
            Comments
          </label>
          <Input
            id="max-comments"
            type="number"
            min={1}
            max={500}
            value={maxComments}
            onChange={(event) => setMaxComments(Number(event.target.value))}
          />
        </div>
        <div className="flex items-end">
          <Button className="w-full md:w-auto" type="submit" disabled={isSubmitting}>
            {isSubmitting ? (
              <Loader2 aria-hidden className="h-4 w-4 animate-spin" />
            ) : (
              <Search aria-hidden className="h-4 w-4" />
            )}
            Analyze
          </Button>
        </div>
      </div>
      {error ? <p className="mt-2 text-sm text-destructive">{error}</p> : null}
    </form>
  );
}
