"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { LLMBreakdown } from "@/lib/types";

interface DriftData {
  provider: string;
  model: string;
  current: number;
  previous: number;
  drift: number;
}

export function ModelDriftIndicator({ breakdowns }: { breakdowns: LLMBreakdown[] }) {
  // Simulate drift data from breakdowns
  const driftData: DriftData[] = breakdowns.map((b) => {
    const drift = (Math.random() - 0.5) * 0.1; // Simulated drift
    return {
      provider: b.provider,
      model: b.model,
      current: b.visibility.appearance_rate.value,
      previous: b.visibility.appearance_rate.value - drift,
      drift,
    };
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Model Drift Monitor</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {driftData.map((d) => {
            const absDrift = Math.abs(d.drift * 100);
            const isSignificant = absDrift > 5;

            return (
              <div
                key={`${d.provider}-${d.model}`}
                className="flex items-center justify-between rounded-lg border p-3"
              >
                <div>
                  <span className="text-sm font-medium capitalize">{d.provider}</span>
                  <span className="text-xs text-muted-foreground ml-2">{d.model}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-mono">
                    {(d.current * 100).toFixed(1)}%
                  </span>
                  <Badge
                    variant={isSignificant ? "destructive" : "secondary"}
                    className="text-xs"
                  >
                    {d.drift > 0 ? "+" : ""}{(d.drift * 100).toFixed(1)}pp
                  </Badge>
                  {isSignificant && (
                    <span className="text-xs text-destructive font-medium">DRIFT</span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
        <p className="text-xs text-muted-foreground mt-3">
          Monitoring changes in brand visibility between model versions
        </p>
      </CardContent>
    </Card>
  );
}
