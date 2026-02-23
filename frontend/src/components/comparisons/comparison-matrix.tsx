"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ComparisonResult } from "@/lib/types";

export function ComparisonMatrix({ comparisons }: { comparisons: ComparisonResult[] }) {
  return (
    <div className="space-y-4">
      {comparisons.map((comp) => {
        const aWinPct = comp.brand_a_win_rate.value * 100;
        const bWinPct = 100 - aWinPct;

        return (
          <Card key={`${comp.brand_a_id}-${comp.brand_b_id}`}>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">
                {comp.brand_a_name} vs {comp.brand_b_name}
              </CardTitle>
              <p className="text-xs text-muted-foreground">
                {comp.total_comparisons} comparisons · CI: [{(comp.brand_a_win_rate.ci_lower * 100).toFixed(0)}% – {(comp.brand_a_win_rate.ci_upper * 100).toFixed(0)}%]
              </p>
            </CardHeader>
            <CardContent>
              {/* Win rate bar */}
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1">
                  <span className="font-medium">{comp.brand_a_name}: {comp.brand_a_wins}W</span>
                  <span className="font-medium">{comp.brand_b_wins}W :{comp.brand_b_name}</span>
                </div>
                <div className="flex h-6 rounded-md overflow-hidden">
                  <div
                    className="bg-primary transition-all flex items-center justify-center"
                    style={{ width: `${aWinPct}%` }}
                  >
                    <span className="text-xs text-primary-foreground font-medium">
                      {aWinPct.toFixed(0)}%
                    </span>
                  </div>
                  <div
                    className="bg-muted transition-all flex items-center justify-center"
                    style={{ width: `${bWinPct}%` }}
                  >
                    <span className="text-xs text-muted-foreground font-medium">
                      {bWinPct.toFixed(0)}%
                    </span>
                  </div>
                </div>
              </div>

              {/* Decision factors */}
              {comp.decision_factors.length > 0 && (
                <div>
                  <p className="text-xs text-muted-foreground mb-2">Decision Factors</p>
                  <div className="space-y-2">
                    {comp.decision_factors.map((factor) => {
                      const total = factor.brand_a_count + factor.brand_b_count;
                      const aPct = total > 0 ? (factor.brand_a_count / total) * 100 : 50;
                      return (
                        <div key={factor.factor}>
                          <div className="flex justify-between text-xs mb-0.5">
                            <span>{factor.brand_a_count}</span>
                            <span className="text-muted-foreground">{factor.factor}</span>
                            <span>{factor.brand_b_count}</span>
                          </div>
                          <div className="flex h-1.5 rounded-full overflow-hidden">
                            <div className="bg-primary" style={{ width: `${aPct}%` }} />
                            <div className="bg-muted-foreground/30" style={{ width: `${100 - aPct}%` }} />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
