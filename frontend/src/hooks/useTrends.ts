"use client";

import { useState, useEffect } from "react";
import type { TrendData } from "@/lib/types";
import { mockTrends } from "@/lib/mock-data";

export function useTrends(brandId?: number, metric: string = "appearance_rate") {
  const [data, setData] = useState<TrendData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setData(mockTrends);
      setLoading(false);
    }, 500);
    return () => clearTimeout(timer);
  }, [brandId, metric]);

  return { data, loading, error };
}
