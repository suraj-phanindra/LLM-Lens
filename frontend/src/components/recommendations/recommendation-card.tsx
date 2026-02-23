"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { Recommendation } from "@/lib/types";

const PRIORITY_STYLES = {
  high: "bg-red-100 text-red-800 border-red-200",
  medium: "bg-yellow-100 text-yellow-800 border-yellow-200",
  low: "bg-green-100 text-green-800 border-green-200",
};

const CATEGORY_LABELS: Record<string, string> = {
  positioning: "Positioning",
  visibility: "Visibility",
  sentiment: "Sentiment",
  comparison: "Comparison",
};

export function RecommendationCard({ recommendation }: { recommendation: Recommendation }) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-2">
          <CardTitle className="text-base leading-tight">
            {recommendation.title}
          </CardTitle>
          <div className="flex gap-1.5 shrink-0">
            <Badge
              variant="outline"
              className={PRIORITY_STYLES[recommendation.priority]}
            >
              {recommendation.priority}
            </Badge>
            <Badge variant="secondary">
              {CATEGORY_LABELS[recommendation.category] || recommendation.category}
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-sm text-muted-foreground">{recommendation.description}</p>

        {recommendation.suggested_actions && recommendation.suggested_actions.length > 0 && (
          <div>
            <p className="text-xs font-medium mb-1.5">Suggested Actions</p>
            <ul className="space-y-1">
              {recommendation.suggested_actions.map((action, i) => (
                <li key={i} className="text-sm text-muted-foreground flex gap-2">
                  <span className="text-muted-foreground/50">•</span>
                  {action}
                </li>
              ))}
            </ul>
          </div>
        )}

        {recommendation.evidence && (
          <div className="rounded-md bg-muted p-3">
            <p className="text-xs font-medium mb-1">Evidence</p>
            <div className="text-xs text-muted-foreground space-y-0.5">
              {Object.entries(recommendation.evidence).map(([key, val]) => (
                <div key={key} className="flex justify-between">
                  <span>{key.replace(/_/g, " ")}</span>
                  <span className="font-mono">{String(val)}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
