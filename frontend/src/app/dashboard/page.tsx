"use client";

import { VisibilityOverview } from "@/components/dashboard/visibility-overview";
import { LLMBreakdown } from "@/components/dashboard/llm-breakdown";
import { ShareOfVoiceChart } from "@/components/dashboard/sov-chart";
import { SentimentBreakdown } from "@/components/dashboard/sentiment-breakdown";
import { useBrandVisibility } from "@/hooks/useBrandVisibility";

export default function DashboardPage() {
  const { data, loading } = useBrandVisibility();

  if (loading) {
    return (
      <div className="space-y-4">
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-32 rounded-lg border bg-card animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (!data?.primary_brand) {
    return (
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground mt-2">Configure brands in Settings to get started</p>
      </div>
    );
  }

  const allBrands = [data.primary_brand, ...data.competitors];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground mt-1">
          {data.primary_brand.brand_name} — Brand visibility overview
        </p>
      </div>

      <VisibilityOverview brand={data.primary_brand} />

      <div className="grid gap-6 lg:grid-cols-2">
        <LLMBreakdown data={data.llm_breakdown} />
        <ShareOfVoiceChart brands={allBrands} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SentimentBreakdown brand={data.primary_brand} />
        <div className="space-y-4">
          <h3 className="font-semibold">Competitor Snapshot</h3>
          {data.competitors.map((comp) => (
            <div key={comp.brand_id} className="rounded-lg border p-4">
              <div className="flex justify-between items-center">
                <span className="font-medium">{comp.brand_name}</span>
                <span className="text-sm text-muted-foreground">
                  {(comp.appearance_rate.value * 100).toFixed(1)}% visibility
                </span>
              </div>
              <div className="mt-2 flex gap-4 text-xs text-muted-foreground">
                <span>SoV: {(comp.share_of_voice.value * 100).toFixed(1)}%</span>
                <span>Win: {(comp.win_rate.value * 100).toFixed(1)}%</span>
                <span>Pos: #{comp.avg_position?.value.toFixed(1) || "—"}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
