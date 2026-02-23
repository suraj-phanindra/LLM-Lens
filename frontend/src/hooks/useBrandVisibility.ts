"use client";

import { useState, useEffect } from "react";
import type { DashboardData } from "@/lib/types";
import { mockDashboard } from "@/lib/mock-data";

export function useBrandVisibility() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // TODO: Replace with real API call
    const timer = setTimeout(() => {
      setData(mockDashboard);
      setLoading(false);
    }, 500);
    return () => clearTimeout(timer);
  }, []);

  return { data, loading, error };
}
