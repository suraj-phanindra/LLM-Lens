"use client";

import { useState, useEffect } from "react";
import type { ComparisonResult } from "@/lib/types";
import { mockComparisons } from "@/lib/mock-data";

export function useComparisons() {
  const [data, setData] = useState<ComparisonResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setData(mockComparisons);
      setLoading(false);
    }, 500);
    return () => clearTimeout(timer);
  }, []);

  return { data, loading, error };
}
