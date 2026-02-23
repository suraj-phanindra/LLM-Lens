"use client";

import { ComparisonMatrix } from "@/components/comparisons/comparison-matrix";
import { WhichToChooseCard } from "@/components/comparisons/which-to-choose-card";
import { useComparisons } from "@/hooks/useComparisons";

export default function ComparisonsPage() {
  const { data, loading } = useComparisons();

  if (loading) {
    return (
      <div className="space-y-4">
        <h1 className="text-3xl font-bold tracking-tight">Comparisons</h1>
        <div className="grid gap-4 md:grid-cols-2">
          {[...Array(2)].map((_, i) => (
            <div key={i} className="h-48 rounded-lg border bg-card animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Comparisons</h1>
        <p className="text-muted-foreground mt-1">
          Head-to-head brand comparison analysis across LLMs
        </p>
      </div>

      {data.length === 0 ? (
        <div className="rounded-lg border bg-card p-12 text-center">
          <p className="text-muted-foreground">Run comparison queries to see results</p>
        </div>
      ) : (
        <>
          {/* Which to Choose cards */}
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.map((comp) => (
              <WhichToChooseCard
                key={`${comp.brand_a_id}-${comp.brand_b_id}`}
                comparison={comp}
              />
            ))}
          </div>

          {/* Detailed comparison matrix */}
          <div>
            <h2 className="text-xl font-semibold mb-4">Detailed Analysis</h2>
            <ComparisonMatrix comparisons={data} />
          </div>
        </>
      )}
    </div>
  );
}
