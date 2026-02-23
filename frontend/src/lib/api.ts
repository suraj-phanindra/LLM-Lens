/** API client for LLMLens backend */

const API_BASE = "/api";

async function fetchAPI<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(error.detail || `API error: ${response.status}`);
  }

  return response.json();
}

// Brand APIs
export const brandsAPI = {
  list: (activeOnly = true) =>
    fetchAPI<import("./types").Brand[]>(`/brands?active_only=${activeOnly}`),

  get: (id: number) =>
    fetchAPI<import("./types").Brand>(`/brands/${id}`),

  create: (data: { name: string; domain?: string; category?: string; description?: string; aliases?: string[]; is_primary?: boolean }) =>
    fetchAPI<import("./types").Brand>("/brands", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  update: (id: number, data: Partial<import("./types").Brand>) =>
    fetchAPI<import("./types").Brand>(`/brands/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI<void>(`/brands/${id}`, { method: "DELETE" }),
};

// Query APIs
export const queriesAPI = {
  listTemplates: () =>
    fetchAPI<import("./types").QueryTemplate[]>("/queries/templates"),

  createTemplate: (data: Partial<import("./types").QueryTemplate>) =>
    fetchAPI<import("./types").QueryTemplate>("/queries/templates", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  execute: (data: {
    prompt_text: string;
    llm_providers: string[];
    llm_models?: string[];
    num_runs?: number;
    template_id?: number;
  }) =>
    fetchAPI<import("./types").QueryExecution[]>("/queries/execute", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getExecution: (id: number) =>
    fetchAPI<import("./types").QueryExecution>(`/queries/executions/${id}`),
};

// Dashboard APIs
export const dashboardAPI = {
  get: () =>
    fetchAPI<import("./types").DashboardData>("/dashboard"),
};

// Analysis APIs
export const analysisAPI = {
  getVisibility: (brandId: number) =>
    fetchAPI<import("./types").VisibilitySnapshot[]>(
      `/analysis/visibility/${brandId}`
    ),

  getComparisons: (brandId: number) =>
    fetchAPI<import("./types").ComparisonResult[]>(
      `/analysis/comparisons/${brandId}`
    ),

  getTrends: (brandId: number, metric: string) =>
    fetchAPI<import("./types").TrendData>(
      `/analysis/trends/${brandId}?metric=${metric}`
    ),
};

// Recommendations APIs
export const recommendationsAPI = {
  list: (brandId?: number) =>
    fetchAPI<import("./types").Recommendation[]>(
      `/recommendations${brandId ? `?brand_id=${brandId}` : ""}`
    ),

  dismiss: (id: number) =>
    fetchAPI<void>(`/recommendations/${id}/dismiss`, { method: "POST" }),
};
