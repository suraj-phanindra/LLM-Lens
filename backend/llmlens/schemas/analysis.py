"""Analysis and dashboard schemas."""

from pydantic import BaseModel
from datetime import datetime


class ConfidenceInterval(BaseModel):
    value: float
    ci_lower: float
    ci_upper: float
    sample_size: int


class BrandVisibility(BaseModel):
    brand_id: int
    brand_name: str
    appearance_rate: ConfidenceInterval
    avg_position: ConfidenceInterval | None
    share_of_voice: ConfidenceInterval
    win_rate: ConfidenceInterval
    sentiment_distribution: dict[str, float]
    top_positioning: list[str]


class LLMBreakdown(BaseModel):
    provider: str
    model: str
    visibility: BrandVisibility


class ComparisonResult(BaseModel):
    brand_a_id: int
    brand_a_name: str
    brand_b_id: int
    brand_b_name: str
    brand_a_wins: int
    brand_b_wins: int
    total_comparisons: int
    brand_a_win_rate: ConfidenceInterval
    decision_factors: list[dict]


class DashboardResponse(BaseModel):
    primary_brand: BrandVisibility | None
    competitors: list[BrandVisibility]
    llm_breakdown: list[LLMBreakdown]
    recent_comparisons: list[ComparisonResult]
    last_updated: datetime | None


class VisibilitySnapshotResponse(BaseModel):
    id: int
    brand_id: int
    llm_provider: str
    llm_model: str
    query_type: str | None
    appearance_frequency: ConfidenceInterval
    avg_position: ConfidenceInterval | None
    share_of_voice: ConfidenceInterval
    win_rate: ConfidenceInterval
    sentiment_distribution: dict[str, float]
    top_positioning: list[str]
    period_start: datetime
    period_end: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class RecommendationResponse(BaseModel):
    id: int
    brand_id: int
    title: str
    description: str
    priority: str
    category: str
    evidence: dict | None
    suggested_actions: list[str] | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TrendPoint(BaseModel):
    timestamp: datetime
    value: float
    ci_lower: float
    ci_upper: float


class TrendResponse(BaseModel):
    brand_id: int
    brand_name: str
    metric: str
    data_points: list[TrendPoint]
    change_pct: float | None
    trend_direction: str  # up, down, stable
