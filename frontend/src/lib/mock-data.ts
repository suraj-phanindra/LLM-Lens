/** Mock data fixtures for development */

import type {
  BrandVisibility,
  ComparisonResult,
  DashboardData,
  LLMBreakdown,
  Recommendation,
  TrendData,
  Brand,
} from "./types";

export const mockBrands: Brand[] = [
  {
    id: 1,
    name: "Acme Corp",
    domain: "acme.com",
    category: "SaaS",
    description: "Leading project management platform",
    aliases: ["Acme", "AcmeCorp"],
    is_primary: true,
    is_active: true,
    created_at: "2025-01-01T00:00:00Z",
  },
  {
    id: 2,
    name: "CompetitorX",
    domain: "competitorx.com",
    category: "SaaS",
    description: "Alternative project management tool",
    aliases: null,
    is_primary: false,
    is_active: true,
    created_at: "2025-01-01T00:00:00Z",
  },
  {
    id: 3,
    name: "RivalCo",
    domain: "rivalco.io",
    category: "SaaS",
    description: "Enterprise project management",
    aliases: ["Rival"],
    is_primary: false,
    is_active: true,
    created_at: "2025-01-01T00:00:00Z",
  },
];

const acmeVisibility: BrandVisibility = {
  brand_id: 1,
  brand_name: "Acme Corp",
  appearance_rate: { value: 0.73, ci_lower: 0.65, ci_upper: 0.80, sample_size: 120 },
  avg_position: { value: 2.1, ci_lower: 1.8, ci_upper: 2.4, sample_size: 88 },
  share_of_voice: { value: 0.31, ci_lower: 0.25, ci_upper: 0.37, sample_size: 120 },
  win_rate: { value: 0.62, ci_lower: 0.52, ci_upper: 0.71, sample_size: 60 },
  sentiment_distribution: { positive: 0.55, neutral: 0.35, negative: 0.10 },
  top_positioning: ["feature-rich", "enterprise-grade", "reliable"],
};

const competitorXVisibility: BrandVisibility = {
  brand_id: 2,
  brand_name: "CompetitorX",
  appearance_rate: { value: 0.68, ci_lower: 0.59, ci_upper: 0.76, sample_size: 120 },
  avg_position: { value: 2.8, ci_lower: 2.4, ci_upper: 3.2, sample_size: 82 },
  share_of_voice: { value: 0.27, ci_lower: 0.21, ci_upper: 0.34, sample_size: 120 },
  win_rate: { value: 0.45, ci_lower: 0.35, ci_upper: 0.55, sample_size: 55 },
  sentiment_distribution: { positive: 0.40, neutral: 0.45, negative: 0.15 },
  top_positioning: ["affordable", "user-friendly", "fast-setup"],
};

const rivalCoVisibility: BrandVisibility = {
  brand_id: 3,
  brand_name: "RivalCo",
  appearance_rate: { value: 0.55, ci_lower: 0.46, ci_upper: 0.64, sample_size: 120 },
  avg_position: { value: 3.4, ci_lower: 2.9, ci_upper: 3.9, sample_size: 66 },
  share_of_voice: { value: 0.19, ci_lower: 0.13, ci_upper: 0.26, sample_size: 120 },
  win_rate: { value: 0.35, ci_lower: 0.25, ci_upper: 0.46, sample_size: 45 },
  sentiment_distribution: { positive: 0.30, neutral: 0.50, negative: 0.20 },
  top_positioning: ["enterprise-focused", "scalable", "integrations"],
};

export const mockLLMBreakdown: LLMBreakdown[] = [
  { provider: "openai", model: "gpt-4o", visibility: { ...acmeVisibility, appearance_rate: { value: 0.80, ci_lower: 0.68, ci_upper: 0.89, sample_size: 30 } } },
  { provider: "anthropic", model: "claude-sonnet-4-6", visibility: { ...acmeVisibility, appearance_rate: { value: 0.70, ci_lower: 0.57, ci_upper: 0.81, sample_size: 30 } } },
  { provider: "gemini", model: "gemini-2.0-flash", visibility: { ...acmeVisibility, appearance_rate: { value: 0.67, ci_lower: 0.53, ci_upper: 0.78, sample_size: 30 } } },
  { provider: "perplexity", model: "sonar-pro", visibility: { ...acmeVisibility, appearance_rate: { value: 0.77, ci_lower: 0.64, ci_upper: 0.87, sample_size: 30 } } },
];

export const mockComparisons: ComparisonResult[] = [
  {
    brand_a_id: 1,
    brand_a_name: "Acme Corp",
    brand_b_id: 2,
    brand_b_name: "CompetitorX",
    brand_a_wins: 37,
    brand_b_wins: 23,
    total_comparisons: 60,
    brand_a_win_rate: { value: 0.62, ci_lower: 0.49, ci_upper: 0.73, sample_size: 60 },
    decision_factors: [
      { factor: "Features", brand_a_count: 25, brand_b_count: 12 },
      { factor: "Price", brand_a_count: 8, brand_b_count: 22 },
      { factor: "Ease of use", brand_a_count: 18, brand_b_count: 20 },
      { factor: "Support", brand_a_count: 15, brand_b_count: 8 },
    ],
  },
  {
    brand_a_id: 1,
    brand_a_name: "Acme Corp",
    brand_b_id: 3,
    brand_b_name: "RivalCo",
    brand_a_wins: 42,
    brand_b_wins: 18,
    total_comparisons: 60,
    brand_a_win_rate: { value: 0.70, ci_lower: 0.57, ci_upper: 0.81, sample_size: 60 },
    decision_factors: [
      { factor: "Features", brand_a_count: 28, brand_b_count: 15 },
      { factor: "Price", brand_a_count: 12, brand_b_count: 18 },
      { factor: "Scalability", brand_a_count: 20, brand_b_count: 22 },
    ],
  },
];

export const mockDashboard: DashboardData = {
  primary_brand: acmeVisibility,
  competitors: [competitorXVisibility, rivalCoVisibility],
  llm_breakdown: mockLLMBreakdown,
  recent_comparisons: mockComparisons,
  last_updated: "2025-02-23T12:00:00Z",
};

export const mockRecommendations: Recommendation[] = [
  {
    id: 1,
    brand_id: 1,
    title: "Improve pricing narrative in LLM responses",
    description: "CompetitorX is consistently positioned as more affordable. Consider creating content that highlights value-for-money and TCO advantages.",
    priority: "high",
    category: "positioning",
    evidence: {
      competitor_price_mentions: 22,
      your_price_mentions: 8,
      gap: "2.75x difference in price positioning",
    },
    suggested_actions: [
      "Create ROI calculator content",
      "Publish TCO comparison guides",
      "Highlight included features vs competitor add-ons",
    ],
    status: "active",
    created_at: "2025-02-20T00:00:00Z",
  },
  {
    id: 2,
    brand_id: 1,
    title: "Low visibility on Gemini models",
    description: "Gemini models mention Acme Corp 13% less frequently than OpenAI models. This may indicate gaps in training data representation.",
    priority: "medium",
    category: "visibility",
    evidence: {
      openai_appearance: 0.80,
      gemini_appearance: 0.67,
      delta: -0.13,
    },
    suggested_actions: [
      "Increase presence on Google-indexed platforms",
      "Optimize structured data on website",
      "Create content targeting Gemini-friendly formats",
    ],
    status: "active",
    created_at: "2025-02-19T00:00:00Z",
  },
];

export const mockTrends: TrendData = {
  brand_id: 1,
  brand_name: "Acme Corp",
  metric: "appearance_rate",
  data_points: [
    { timestamp: "2025-01-01T00:00:00Z", value: 0.60, ci_lower: 0.50, ci_upper: 0.70 },
    { timestamp: "2025-01-08T00:00:00Z", value: 0.63, ci_lower: 0.53, ci_upper: 0.73 },
    { timestamp: "2025-01-15T00:00:00Z", value: 0.65, ci_lower: 0.55, ci_upper: 0.75 },
    { timestamp: "2025-01-22T00:00:00Z", value: 0.68, ci_lower: 0.58, ci_upper: 0.78 },
    { timestamp: "2025-01-29T00:00:00Z", value: 0.70, ci_lower: 0.60, ci_upper: 0.80 },
    { timestamp: "2025-02-05T00:00:00Z", value: 0.71, ci_lower: 0.61, ci_upper: 0.81 },
    { timestamp: "2025-02-12T00:00:00Z", value: 0.73, ci_lower: 0.63, ci_upper: 0.83 },
    { timestamp: "2025-02-19T00:00:00Z", value: 0.73, ci_lower: 0.65, ci_upper: 0.80 },
  ],
  change_pct: 21.7,
  trend_direction: "up",
};
