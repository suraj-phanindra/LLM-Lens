"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { ComparisonResult } from "@/lib/types";

export function WhichToChooseCard({ comparison }: { comparison: ComparisonResult }) {
  const isAWinning = comparison.brand_a_win_rate.value > 0.5;
  const winner = isAWinning ? comparison.brand_a_name : comparison.brand_b_name;
  const loser = isAWinning ? comparison.brand_b_name : comparison.brand_a_name;
  const winRate = isAWinning
    ? comparison.brand_a_win_rate.value
    : 1 - comparison.brand_a_win_rate.value;

  // Top 2 factors for winner
  const winnerFactors = comparison.decision_factors
    .sort((a, b) =>
      isAWinning
        ? b.brand_a_count - a.brand_a_count
        : b.brand_b_count - a.brand_b_count
    )
    .slice(0, 2);

  return (
    <Card className="border-2">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm text-muted-foreground">
            Which to Choose?
          </CardTitle>
          <Badge variant="secondary">
            {comparison.total_comparisons} samples
          </Badge>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          <div>
            <p className="text-lg font-bold">{winner}</p>
            <p className="text-sm text-muted-foreground">
              Wins {(winRate * 100).toFixed(0)}% of the time vs {loser}
            </p>
          </div>
          {winnerFactors.length > 0 && (
            <div className="flex gap-2">
              {winnerFactors.map((f) => (
                <Badge key={f.factor} variant="outline" className="text-xs">
                  {f.factor}
                </Badge>
              ))}
            </div>
          )}
          <div className="text-xs text-muted-foreground">
            CI: [{(comparison.brand_a_win_rate.ci_lower * 100).toFixed(0)}% – {(comparison.brand_a_win_rate.ci_upper * 100).toFixed(0)}%]
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
