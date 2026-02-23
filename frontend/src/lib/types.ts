/** Core domain types for LLMLens frontend */

// === Brands ===

export interface Brand {
  id: number;
  name: string;
  domain: string | null;
  category: string | null;
  description: string | null;
  aliases: string[] | null;
  is_primary: boolean;
  is_active: boolean;
  created_at: string;
}

export interface BrandGroup {
  id: number;
  name: string;
  description: string | null;
  members: BrandGroupMember[];
  created_at: string;
}

export interface BrandGroupMember {
  brand_id: number;
  role: "primary" | "competitor";
}

// === Confidence Intervals ===

export interface ConfidenceInterval {
  value: number;
  ci_lower: number;
  ci_upper: number;
  sample_size: number;
}

// === Visibility ===

export interface BrandVisibility {
  brand_id: number;
  brand_name: string;
  appearance_rate: ConfidenceInterval;
  avg_position: ConfidenceInterval | null;
  share_of_voice: ConfidenceInterval;
  win_rate: ConfidenceInterval;
  sentiment_distribution: Record<string, number>;
  top_positioning: string[];
}

export interface LLMBreakdown {
  provider: string;
  model: string;
  visibility: BrandVisibility;
}

// === Comparisons ===

export interface ComparisonResult {
  brand_a_id: number;
  brand_a_name: string;
  brand_b_id: number;
  brand_b_name: string;
  brand_a_wins: number;
  brand_b_wins: number;
  total_comparisons: number;
  brand_a_win_rate: ConfidenceInterval;
  decision_factors: DecisionFactor[];
}

export interface DecisionFactor {
  factor: string;
  brand_a_count: number;
  brand_b_count: number;
}

// === Queries ===

export type QueryType =
  | "comparison"
  | "recommendation"
  | "which_to_choose"
  | "pros_cons"
  | "buyer_guide"
  | "general";

export type ExecutionStatus =
  | "pending"
  | "running"
  | "completed"
  | "failed"
  | "cancelled";

export interface QueryTemplate {
  id: number;
  name: string;
  template: string;
  query_type: QueryType;
  variables: Record<string, string> | null;
  category: string | null;
  frequency_hours: number;
  runs_per_execution: number;
  is_active: boolean;
  created_at: string;
}

export interface QueryExecution {
  id: number;
  template_id: number | null;
  prompt_text: string;
  llm_provider: string;
  llm_model: string;
  status: ExecutionStatus;
  total_runs: number;
  completed_runs: number;
  failed_runs: number;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  error_message: string | null;
}

// === LLM Responses ===

export type SentimentLabel = "positive" | "neutral" | "negative" | "mixed";
export type ComparisonType = "direct" | "feature" | "price" | "overall" | "none";

export interface LLMResponse {
  id: number;
  execution_id: number;
  run_number: number;
  provider: string;
  model: string;
  prompt: string;
  response_text: string;
  response_tokens: number | null;
  latency_ms: number | null;
  cost_usd: number | null;
  created_at: string;
}

export interface BrandMention {
  id: number;
  response_id: number;
  brand_id: number;
  mention_text: string;
  position: number | null;
  total_brands_mentioned: number | null;
  sentiment: SentimentLabel;
  sentiment_score: number | null;
  context_snippet: string | null;
  comparison_type: ComparisonType;
  comparison_winner: boolean | null;
  comparison_positioning: string | null;
  compared_against_brand_ids: number[] | null;
  decision_factors: string[] | null;
  created_at: string;
}

// === Analysis ===

export interface VisibilitySnapshot {
  id: number;
  brand_id: number;
  llm_provider: string;
  llm_model: string;
  query_type: string | null;
  appearance_frequency: ConfidenceInterval;
  avg_position: ConfidenceInterval | null;
  share_of_voice: ConfidenceInterval;
  win_rate: ConfidenceInterval;
  sentiment_distribution: Record<string, number>;
  top_positioning: string[];
  period_start: string;
  period_end: string;
  created_at: string;
}

export interface TrendPoint {
  timestamp: string;
  value: number;
  ci_lower: number;
  ci_upper: number;
}

export interface TrendData {
  brand_id: number;
  brand_name: string;
  metric: string;
  data_points: TrendPoint[];
  change_pct: number | null;
  trend_direction: "up" | "down" | "stable";
}

// === Recommendations ===

export type RecommendationPriority = "high" | "medium" | "low";
export type RecommendationStatus = "active" | "dismissed" | "completed";

export interface Recommendation {
  id: number;
  brand_id: number;
  title: string;
  description: string;
  priority: RecommendationPriority;
  category: string;
  evidence: Record<string, unknown> | null;
  suggested_actions: string[] | null;
  status: RecommendationStatus;
  created_at: string;
}

// === Dashboard ===

export interface DashboardData {
  primary_brand: BrandVisibility | null;
  competitors: BrandVisibility[];
  llm_breakdown: LLMBreakdown[];
  recent_comparisons: ComparisonResult[];
  last_updated: string | null;
}

// === LLM Providers ===

export type LLMProvider = "openai" | "anthropic" | "gemini" | "perplexity";

export interface LLMProviderInfo {
  id: LLMProvider;
  name: string;
  models: string[];
  color: string;
}

export const LLM_PROVIDERS: LLMProviderInfo[] = [
  {
    id: "openai",
    name: "OpenAI",
    models: ["gpt-4o", "gpt-4o-mini"],
    color: "#10a37f",
  },
  {
    id: "anthropic",
    name: "Anthropic",
    models: ["claude-sonnet-4-6", "claude-haiku-4-5-20251001"],
    color: "#d4a574",
  },
  {
    id: "gemini",
    name: "Google Gemini",
    models: ["gemini-2.0-flash", "gemini-2.0-flash-lite"],
    color: "#4285f4",
  },
  {
    id: "perplexity",
    name: "Perplexity",
    models: ["sonar", "sonar-pro"],
    color: "#20b2aa",
  },
];
