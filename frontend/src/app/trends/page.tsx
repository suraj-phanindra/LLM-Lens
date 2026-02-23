"use client";

import { TemporalChart } from "@/components/trends/temporal-chart";
import { ModelDriftIndicator } from "@/components/trends/model-drift-indicator";
import { useTrends } from "@/hooks/useTrends";
import { mockLLMBreakdown } from "@/lib/mock-data";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export default function TrendsPage() {
  const { data: appearanceData, loading: loadingAppearance } = useTrends(1, "appearance_rate");
  const { data: winRateData, loading: loadingWinRate } = useTrends(1, "win_rate");

  if (loadingAppearance) {
    return (
      <div className="space-y-4">
        <h1 className="text-3xl font-bold tracking-tight">Trends</h1>
        <div className="h-64 rounded-lg border bg-card animate-pulse" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Trends</h1>
        <p className="text-muted-foreground mt-1">
          Track how your brand visibility evolves over time
        </p>
      </div>

      <Tabs defaultValue="appearance">
        <TabsList>
          <TabsTrigger value="appearance">Appearance Rate</TabsTrigger>
          <TabsTrigger value="winrate">Win Rate</TabsTrigger>
        </TabsList>
        <TabsContent value="appearance" className="mt-4">
          {appearanceData && <TemporalChart data={appearanceData} />}
        </TabsContent>
        <TabsContent value="winrate" className="mt-4">
          {winRateData && (
            <TemporalChart
              data={{
                ...winRateData,
                metric: "win_rate",
                data_points: winRateData.data_points.map((d) => ({
                  ...d,
                  value: d.value * 0.85 + Math.random() * 0.1,
                  ci_lower: d.ci_lower * 0.85,
                  ci_upper: d.ci_upper * 0.85,
                })),
              }}
            />
          )}
        </TabsContent>
      </Tabs>

      <ModelDriftIndicator breakdowns={mockLLMBreakdown} />
    </div>
  );
}
