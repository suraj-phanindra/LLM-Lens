"use client";

import { RecommendationCard } from "@/components/recommendations/recommendation-card";
import { mockRecommendations } from "@/lib/mock-data";

export default function RecommendationsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Recommendations</h1>
        <p className="text-muted-foreground mt-1">
          Actionable suggestions to improve brand positioning in AI-generated answers
        </p>
      </div>

      <div className="space-y-4">
        {mockRecommendations.map((rec) => (
          <RecommendationCard key={rec.id} recommendation={rec} />
        ))}
      </div>
    </div>
  );
}
