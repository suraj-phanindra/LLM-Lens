"""Aggregated analysis and recommendation models."""

from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, Text, ForeignKey, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from llmlens.core.database import Base


class RecommendationPriority(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecommendationStatus(str, enum.Enum):
    ACTIVE = "active"
    DISMISSED = "dismissed"
    COMPLETED = "completed"


class VisibilitySnapshot(Base):
    __tablename__ = "visibility_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id", ondelete="CASCADE"))
    llm_provider: Mapped[str] = mapped_column(String(50))
    llm_model: Mapped[str] = mapped_column(String(100))
    query_type: Mapped[str | None] = mapped_column(String(50))
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Probabilistic metrics
    total_queries: Mapped[int] = mapped_column(Integer, default=0)
    appearances: Mapped[int] = mapped_column(Integer, default=0)
    appearance_frequency: Mapped[float] = mapped_column(Float, default=0.0)
    appearance_ci_lower: Mapped[float] = mapped_column(Float, default=0.0)
    appearance_ci_upper: Mapped[float] = mapped_column(Float, default=0.0)

    avg_position: Mapped[float | None] = mapped_column(Float)
    position_ci_lower: Mapped[float | None] = mapped_column(Float)
    position_ci_upper: Mapped[float | None] = mapped_column(Float)

    # Share of voice
    share_of_voice: Mapped[float] = mapped_column(Float, default=0.0)
    sov_ci_lower: Mapped[float] = mapped_column(Float, default=0.0)
    sov_ci_upper: Mapped[float] = mapped_column(Float, default=0.0)

    # Comparison metrics
    comparison_wins: Mapped[int] = mapped_column(Integer, default=0)
    comparison_losses: Mapped[int] = mapped_column(Integer, default=0)
    comparison_total: Mapped[int] = mapped_column(Integer, default=0)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0)
    win_rate_ci_lower: Mapped[float] = mapped_column(Float, default=0.0)
    win_rate_ci_upper: Mapped[float] = mapped_column(Float, default=0.0)

    # Sentiment distribution
    positive_pct: Mapped[float] = mapped_column(Float, default=0.0)
    neutral_pct: Mapped[float] = mapped_column(Float, default=0.0)
    negative_pct: Mapped[float] = mapped_column(Float, default=0.0)

    # Positioning
    top_positioning_labels: Mapped[str | None] = mapped_column(Text)  # JSON array
    top_decision_factors: Mapped[str | None] = mapped_column(Text)  # JSON array

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    brand: Mapped["Brand"] = relationship(back_populates="snapshots")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    priority: Mapped[RecommendationPriority] = mapped_column(
        Enum(RecommendationPriority), default=RecommendationPriority.MEDIUM
    )
    category: Mapped[str] = mapped_column(String(100))  # visibility, sentiment, comparison, positioning
    evidence: Mapped[str | None] = mapped_column(Text)  # JSON with supporting data
    suggested_actions: Mapped[str | None] = mapped_column(Text)  # JSON array of actions
    status: Mapped[RecommendationStatus] = mapped_column(
        Enum(RecommendationStatus), default=RecommendationStatus.ACTIVE
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
