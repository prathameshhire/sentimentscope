import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

const VIDEO_ID_PATTERN = /^[A-Za-z0-9_-]{11}$/;

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

export function extractVideoId(value: string): string | null {
  const candidate = value.trim();
  if (VIDEO_ID_PATTERN.test(candidate)) {
    return candidate;
  }

  try {
    const url = new URL(candidate);
    if (url.hostname === 'youtu.be') {
      const id = url.pathname.split('/').filter(Boolean)[0];
      return id && VIDEO_ID_PATTERN.test(id) ? id : null;
    }
    if (
      ['youtube.com', 'www.youtube.com', 'm.youtube.com', 'music.youtube.com'].includes(
        url.hostname,
      )
    ) {
      if (url.pathname === '/watch') {
        const id = url.searchParams.get('v');
        return id && VIDEO_ID_PATTERN.test(id) ? id : null;
      }
      const parts = url.pathname.split('/').filter(Boolean);
      if (parts[0] === 'shorts' && VIDEO_ID_PATTERN.test(parts[1] ?? '')) {
        return parts[1];
      }
    }
  } catch {
    return null;
  }

  return null;
}
