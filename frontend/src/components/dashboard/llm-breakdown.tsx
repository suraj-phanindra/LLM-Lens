"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import type { LLMBreakdown as LLMBreakdownType } from "@/lib/types";

const PROVIDER_COLORS: Record<string, string> = {
  openai: "bg-emerald-500",
  anthropic: "bg-amber-500",
  gemini: "bg-blue-500",
  perplexity: "bg-teal-500",
};

const PROVIDER_LABELS: Record<string, string> = {
  openai: "OpenAI",
  anthropic: "Anthropic",
  gemini: "Gemini",
  perplexity: "Perplexity",
};

export function LLMBreakdown({ data }: { data: LLMBreakdownType[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Visibility by LLM Provider</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {data.map((item) => (
          <div key={`${item.provider}-${item.model}`} className="space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className={`h-3 w-3 rounded-full ${PROVIDER_COLORS[item.provider] || "bg-gray-500"}`} />
                <span className="text-sm font-medium">
                  {PROVIDER_LABELS[item.provider] || item.provider}
                </span>
                <span className="text-xs text-muted-foreground">{item.model}</span>
              </div>
              <span className="text-sm font-bold">
                {(item.visibility.appearance_rate.value * 100).toFixed(1)}%
              </span>
            </div>
            <div className="relative">
              <Progress value={item.visibility.appearance_rate.value * 100} className="h-2" />
              {/* CI range indicator */}
              <div
                className="absolute top-0 h-2 border-l border-r border-foreground/30"
                style={{
                  left: `${item.visibility.appearance_rate.ci_lower * 100}%`,
                  width: `${(item.visibility.appearance_rate.ci_upper - item.visibility.appearance_rate.ci_lower) * 100}%`,
                }}
              />
            </div>
            <p className="text-xs text-muted-foreground">
              CI: [{(item.visibility.appearance_rate.ci_lower * 100).toFixed(1)}% – {(item.visibility.appearance_rate.ci_upper * 100).toFixed(1)}%]
              · n={item.visibility.appearance_rate.sample_size}
            </p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
