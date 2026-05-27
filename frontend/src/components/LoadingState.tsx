import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';

export function LoadingState() {
  return (
    <div className="space-y-6" aria-label="Loading analysis">
      <Card>
        <div className="grid gap-4 p-4 md:grid-cols-[14rem_1fr]">
          <Skeleton className="aspect-video w-full" />
          <div className="space-y-3">
            <Skeleton className="h-6 w-28" />
            <Skeleton className="h-8 w-full max-w-xl" />
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        </div>
      </Card>
      <div className="grid gap-6 lg:grid-cols-2">
        {[0, 1, 2, 3].map((item) => (
          <Card key={item}>
            <CardHeader>
              <Skeleton className="h-5 w-36" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-64 w-full" />
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
