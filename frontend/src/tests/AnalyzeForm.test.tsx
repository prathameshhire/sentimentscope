import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { AnalyzeForm } from '@/components/AnalyzeForm';

describe('AnalyzeForm', () => {
  it('shows an inline error for invalid input', () => {
    const handleSubmit = vi.fn();
    render(<AnalyzeForm onSubmit={handleSubmit} />);

    fireEvent.change(screen.getByLabelText(/youtube url/i), {
      target: { value: 'not-a-youtube-video' },
    });
    fireEvent.click(screen.getByRole('button', { name: /analyze/i }));

    expect(screen.getByText(/enter a valid youtube url/i)).toBeInTheDocument();
    expect(handleSubmit).not.toHaveBeenCalled();
  });

  it('submits valid URLs with max comment count', () => {
    const handleSubmit = vi.fn();
    render(<AnalyzeForm onSubmit={handleSubmit} />);

    fireEvent.change(screen.getByLabelText(/youtube url/i), {
      target: { value: 'https://www.youtube.com/watch?v=abcDEF123_4' },
    });
    fireEvent.change(screen.getByLabelText(/comments/i), {
      target: { value: '250' },
    });
    fireEvent.click(screen.getByRole('button', { name: /analyze/i }));

    expect(handleSubmit).toHaveBeenCalledWith(
      'https://www.youtube.com/watch?v=abcDEF123_4',
      250,
    );
  });
});
