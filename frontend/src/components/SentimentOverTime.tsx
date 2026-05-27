import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { SentimentTimeseriesPoint } from '@/types/api';

interface SentimentOverTimeProps {
  points: SentimentTimeseriesPoint[];
}

export function SentimentOverTime({ points }: SentimentOverTimeProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Sentiment over time</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={points}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="date" minTickGap={28} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="positive" stroke="#047857" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="neutral" stroke="#b45309" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="negative" stroke="#be123c" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}
