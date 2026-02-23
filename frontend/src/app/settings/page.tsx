"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { mockBrands } from "@/lib/mock-data";
import type { Brand } from "@/lib/types";

export default function SettingsPage() {
  const [brands] = useState<Brand[]>(mockBrands);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground mt-1">
          Manage brands, competitors, and monitoring configuration
        </p>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Brands & Competitors</CardTitle>
          <Button size="sm">Add Brand</Button>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {brands.map((brand) => (
              <div
                key={brand.id}
                className="flex items-center justify-between rounded-lg border p-4"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{brand.name}</span>
                    {brand.is_primary && <Badge variant="default">Primary</Badge>}
                    <Badge variant="outline">{brand.category}</Badge>
                  </div>
                  <p className="text-sm text-muted-foreground mt-0.5">
                    {brand.domain} · {brand.description}
                  </p>
                </div>
                <Button variant="ghost" size="sm">
                  Edit
                </Button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>LLM API Keys</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[
              { name: "OpenAI", env: "OPENAI_API_KEY" },
              { name: "Anthropic", env: "ANTHROPIC_API_KEY" },
              { name: "Google Gemini", env: "GOOGLE_API_KEY" },
              { name: "Perplexity", env: "PERPLEXITY_API_KEY" },
            ].map((provider) => (
              <div
                key={provider.name}
                className="flex items-center justify-between rounded-lg border p-4"
              >
                <div>
                  <span className="font-medium">{provider.name}</span>
                  <p className="text-xs text-muted-foreground">{provider.env}</p>
                </div>
                <Badge variant="outline">Set via .env</Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
