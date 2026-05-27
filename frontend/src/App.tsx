import { BarChart3 } from 'lucide-react';
import { Link, Route, Routes } from 'react-router-dom';

import { HomePage } from '@/pages/HomePage';
import { ResultsPage } from '@/pages/ResultsPage';

export default function App() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b bg-background/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <Link to="/" className="flex items-center gap-2 text-lg font-semibold">
            <span className="flex h-9 w-9 items-center justify-center rounded-md bg-primary text-primary-foreground">
              <BarChart3 aria-hidden className="h-5 w-5" />
            </span>
            SentimentScope
          </Link>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/results/:videoId" element={<ResultsPage />} />
        </Routes>
      </main>
    </div>
  );
}
