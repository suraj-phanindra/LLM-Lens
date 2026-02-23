"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { BrandVisibility } from "@/lib/types";

const SENTIMENT_COLORS = {
  positive: "#22c55e",
  neutral: "#a1a1aa",
  negative: "#ef4444",
};

export function SentimentBreakdown({ brand }: { brand: BrandVisibility }) {
  const { sentiment_distribution } = brand;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Sentiment Distribution</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex h-6 rounded-md overflow-hidden mb-4">
          {Object.entries(sentiment_distribution).map(([label, value]) => (
            <div
              key={label}
              style={{
                width: `${value * 100}%`,
                backgroundColor: SENTIMENT_COLORS[label as keyof typeof SENTIMENT_COLORS] || "#d4d4d8",
              }}
              title={`${label}: ${(value * 100).toFixed(0)}%`}
            />
          ))}
        </div>
        <div className="grid grid-cols-3 gap-4">
          {Object.entries(sentiment_distribution).map(([label, value]) => (
            <div key={label} className="text-center">
              <div className="flex items-center justify-center gap-1.5 mb-1">
                <div
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ backgroundColor: SENTIMENT_COLORS[label as keyof typeof SENTIMENT_COLORS] || "#d4d4d8" }}
                />
                <span className="text-xs text-muted-foreground capitalize">{label}</span>
              </div>
              <span className="text-lg font-bold">{(value * 100).toFixed(0)}%</span>
            </div>
          ))}
        </div>
        {brand.top_positioning.length > 0 && (
          <div className="mt-4 pt-4 border-t">
            <p className="text-xs text-muted-foreground mb-2">Top Positioning Labels</p>
            <div className="flex flex-wrap gap-1.5">
              {brand.top_positioning.map((label) => (
                <span
                  key={label}
                  className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs"
                >
                  {label}
                </span>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
