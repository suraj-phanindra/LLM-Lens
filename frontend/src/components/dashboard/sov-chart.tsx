"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { BrandVisibility } from "@/lib/types";

const COLORS = ["#18181b", "#3b82f6", "#f97316", "#22c55e", "#a855f7"];

export function ShareOfVoiceChart({ brands }: { brands: BrandVisibility[] }) {
  const total = brands.reduce((sum, b) => sum + b.share_of_voice.value, 0);
  const otherShare = Math.max(0, 1 - total);

  const segments = [
    ...brands.map((b, i) => ({
      name: b.brand_name,
      value: b.share_of_voice.value,
      color: COLORS[i % COLORS.length],
      ci: `[${(b.share_of_voice.ci_lower * 100).toFixed(1)}% – ${(b.share_of_voice.ci_upper * 100).toFixed(1)}%]`,
    })),
    ...(otherShare > 0.01
      ? [{ name: "Others", value: otherShare, color: "#d4d4d8", ci: "" }]
      : []),
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Share of Voice</CardTitle>
      </CardHeader>
      <CardContent>
        {/* Horizontal stacked bar */}
        <div className="flex h-8 rounded-md overflow-hidden mb-4">
          {segments.map((seg) => (
            <div
              key={seg.name}
              className="transition-all"
              style={{
                width: `${seg.value * 100}%`,
                backgroundColor: seg.color,
              }}
              title={`${seg.name}: ${(seg.value * 100).toFixed(1)}%`}
            />
          ))}
        </div>
        {/* Legend */}
        <div className="space-y-2">
          {segments.map((seg) => (
            <div key={seg.name} className="flex items-center justify-between text-sm">
              <div className="flex items-center gap-2">
                <div
                  className="h-3 w-3 rounded-sm"
                  style={{ backgroundColor: seg.color }}
                />
                <span>{seg.name}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="font-medium">{(seg.value * 100).toFixed(1)}%</span>
                {seg.ci && (
                  <span className="text-xs text-muted-foreground">{seg.ci}</span>
                )}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
