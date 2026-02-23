"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { QueryExecution } from "@/lib/types";

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  running: "bg-blue-100 text-blue-800",
  completed: "bg-green-100 text-green-800",
  failed: "bg-red-100 text-red-800",
  cancelled: "bg-gray-100 text-gray-800",
};

export function ResponseViewer({ executions }: { executions: QueryExecution[] }) {
  if (executions.length === 0) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <p className="text-muted-foreground">
            Run a query above to see results with statistical analysis
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-3">
      {executions.map((exec) => (
        <Card key={exec.id}>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-mono truncate max-w-[400px]">
                {exec.prompt_text}
              </CardTitle>
              <Badge className={STATUS_STYLES[exec.status] || ""}>
                {exec.status}
              </Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-4 gap-4 text-sm">
              <div>
                <span className="text-muted-foreground">Provider</span>
                <p className="font-medium capitalize">{exec.llm_provider}</p>
              </div>
              <div>
                <span className="text-muted-foreground">Model</span>
                <p className="font-medium">{exec.llm_model}</p>
              </div>
              <div>
                <span className="text-muted-foreground">Progress</span>
                <p className="font-medium">
                  {exec.completed_runs}/{exec.total_runs} runs
                </p>
              </div>
              <div>
                <span className="text-muted-foreground">Failed</span>
                <p className="font-medium">{exec.failed_runs}</p>
              </div>
            </div>
            {exec.error_message && (
              <div className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">
                {exec.error_message}
              </div>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
