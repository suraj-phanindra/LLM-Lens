"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ResponseViewer } from "@/components/explorer/response-viewer";
import { LLM_PROVIDERS } from "@/lib/types";
import type { LLMProvider, QueryExecution } from "@/lib/types";

const EXAMPLE_PROMPTS = [
  "Compare {brand_a} vs {brand_b} for enterprise project management. Which would you recommend?",
  "What are the best project management tools for startups?",
  "I'm choosing between {brand_a} and {brand_b}. Which should I pick for a remote team?",
  "List the pros and cons of {brand}.",
];

export default function ExplorerPage() {
  const [prompt, setPrompt] = useState("");
  const [selectedProviders, setSelectedProviders] = useState<LLMProvider[]>(["openai"]);
  const [numRuns, setNumRuns] = useState(10);
  const [isRunning, setIsRunning] = useState(false);
  const [executions, setExecutions] = useState<QueryExecution[]>([]);

  const toggleProvider = (id: LLMProvider) => {
    setSelectedProviders((prev) =>
      prev.includes(id) ? prev.filter((p) => p !== id) : [...prev, id]
    );
  };

  const handleRun = async () => {
    if (!prompt.trim() || selectedProviders.length === 0) return;
    setIsRunning(true);

    // Create mock executions for each provider
    const newExecutions: QueryExecution[] = selectedProviders.map((provider) => ({
      id: Date.now() + Math.random(),
      template_id: null,
      prompt_text: prompt,
      llm_provider: provider,
      llm_model: LLM_PROVIDERS.find((p) => p.id === provider)?.models[0] || "unknown",
      status: "running" as const,
      total_runs: numRuns,
      completed_runs: 0,
      failed_runs: 0,
      started_at: new Date().toISOString(),
      completed_at: null,
      created_at: new Date().toISOString(),
      error_message: null,
    }));

    setExecutions((prev) => [...newExecutions, ...prev]);

    // Simulate completion
    setTimeout(() => {
      setExecutions((prev) =>
        prev.map((e) =>
          newExecutions.find((ne) => ne.id === e.id)
            ? { ...e, status: "completed" as const, completed_runs: numRuns, completed_at: new Date().toISOString() }
            : e
        )
      );
      setIsRunning(false);
    }, 3000);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Query Explorer</h1>
        <p className="text-muted-foreground mt-1">
          Test custom prompts and see real-time brand analysis
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Run a Query</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="text-sm font-medium mb-1.5 block">Prompt</label>
            <textarea
              className="w-full rounded-md border bg-background px-3 py-2 text-sm min-h-[100px] focus:outline-none focus:ring-1 focus:ring-ring resize-y"
              placeholder="Enter your query prompt..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <div className="mt-2 flex flex-wrap gap-1.5">
              {EXAMPLE_PROMPTS.map((ep, i) => (
                <button
                  key={i}
                  onClick={() => setPrompt(ep)}
                  className="text-xs rounded-full border px-2.5 py-1 text-muted-foreground hover:bg-accent transition-colors"
                >
                  {ep.length > 60 ? ep.slice(0, 60) + "..." : ep}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-sm font-medium mb-1.5 block">LLM Providers</label>
            <div className="flex flex-wrap gap-2">
              {LLM_PROVIDERS.map((provider) => (
                <button
                  key={provider.id}
                  onClick={() => toggleProvider(provider.id)}
                  className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-sm transition-colors ${
                    selectedProviders.includes(provider.id)
                      ? "bg-primary text-primary-foreground border-primary"
                      : "bg-background text-foreground hover:bg-accent"
                  }`}
                >
                  <div
                    className="h-2 w-2 rounded-full"
                    style={{ backgroundColor: provider.color }}
                  />
                  {provider.name}
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-end gap-4">
            <div>
              <label className="text-sm font-medium mb-1.5 block">Runs per LLM</label>
              <input
                type="number"
                min={1}
                max={100}
                value={numRuns}
                onChange={(e) => setNumRuns(parseInt(e.target.value) || 10)}
                className="w-24 rounded-md border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-ring"
              />
            </div>
            <Button onClick={handleRun} disabled={isRunning || !prompt.trim() || selectedProviders.length === 0}>
              {isRunning ? "Running..." : "Run Query"}
            </Button>
            <p className="text-xs text-muted-foreground self-center">
              Est. cost: ~${((selectedProviders.length * numRuns * 0.001)).toFixed(3)}
            </p>
          </div>
        </CardContent>
      </Card>

      <div>
        <h2 className="text-xl font-semibold mb-4">Results</h2>
        <ResponseViewer executions={executions} />
      </div>
    </div>
  );
}
