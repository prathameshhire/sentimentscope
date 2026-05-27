import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { SentimentDistribution as Distribution } from '@/types/api';

interface SentimentDistributionProps {
  distribution: Distribution;
}

const COLORS = {
  positive: '#047857',
  neutral: '#b45309',
  negative: '#be123c',
};

export function SentimentDistribution({ distribution }: SentimentDistributionProps) {
  const data = [
    { label: 'Positive', count: distribution.positive, fill: COLORS.positive },
    { label: 'Neutral', count: distribution.neutral, fill: COLORS.neutral },
    { label: 'Negative', count: distribution.negative, fill: COLORS.negative },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Distribution</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" />
              <YAxis allowDecimals={false} />
              <Tooltip cursor={{ fill: 'rgba(15, 118, 110, 0.08)' }} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {data.map((entry) => (
                  <Cell key={entry.label} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}
