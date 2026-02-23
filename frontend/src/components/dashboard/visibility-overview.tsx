"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { BrandVisibility } from "@/lib/types";

function formatPct(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

function CIDisplay({ value, lower, upper }: { value: number; lower: number; upper: number }) {
  return (
    <div>
      <span className="text-2xl font-bold">{formatPct(value)}</span>
      <span className="text-xs text-muted-foreground ml-2">
        [{formatPct(lower)} – {formatPct(upper)}]
      </span>
    </div>
  );
}

export function VisibilityOverview({ brand }: { brand: BrandVisibility }) {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Appearance Rate
          </CardTitle>
        </CardHeader>
        <CardContent>
          <CIDisplay
            value={brand.appearance_rate.value}
            lower={brand.appearance_rate.ci_lower}
            upper={brand.appearance_rate.ci_upper}
          />
          <p className="text-xs text-muted-foreground mt-1">
            n={brand.appearance_rate.sample_size}
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Share of Voice
          </CardTitle>
        </CardHeader>
        <CardContent>
          <CIDisplay
            value={brand.share_of_voice.value}
            lower={brand.share_of_voice.ci_lower}
            upper={brand.share_of_voice.ci_upper}
          />
          <p className="text-xs text-muted-foreground mt-1">
            n={brand.share_of_voice.sample_size}
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Win Rate
          </CardTitle>
        </CardHeader>
        <CardContent>
          <CIDisplay
            value={brand.win_rate.value}
            lower={brand.win_rate.ci_lower}
            upper={brand.win_rate.ci_upper}
          />
          <p className="text-xs text-muted-foreground mt-1">
            n={brand.win_rate.sample_size}
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium text-muted-foreground">
            Avg Position
          </CardTitle>
        </CardHeader>
        <CardContent>
          {brand.avg_position ? (
            <>
              <div>
                <span className="text-2xl font-bold">
                  #{brand.avg_position.value.toFixed(1)}
                </span>
                <span className="text-xs text-muted-foreground ml-2">
                  [{brand.avg_position.ci_lower.toFixed(1)} – {brand.avg_position.ci_upper.toFixed(1)}]
                </span>
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                n={brand.avg_position.sample_size}
              </p>
            </>
          ) : (
            <span className="text-2xl font-bold text-muted-foreground">—</span>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
