"use client";

import { useState, useCallback } from "react";
import type { QueryExecution, LLMProvider } from "@/lib/types";

export function useQueryExplorer() {
  const [executions, setExecutions] = useState<QueryExecution[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runQuery = useCallback(
    async (prompt: string, providers: LLMProvider[], numRuns: number = 30) => {
      setLoading(true);
      setError(null);
      try {
        // TODO: Replace with real API call
        const mockExecution: QueryExecution = {
          id: Date.now(),
          template_id: null,
          prompt_text: prompt,
          llm_provider: providers[0],
          llm_model: "mock-model",
          status: "running",
          total_runs: numRuns,
          completed_runs: 0,
          failed_runs: 0,
          started_at: new Date().toISOString(),
          completed_at: null,
          created_at: new Date().toISOString(),
          error_message: null,
        };
        setExecutions((prev) => [mockExecution, ...prev]);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to start query");
      } finally {
        setLoading(false);
      }
    },
    []
  );

  return { executions, loading, error, runQuery };
}
