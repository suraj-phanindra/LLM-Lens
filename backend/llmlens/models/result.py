"""LLM response and brand mention models."""

from datetime import datetime
from sqlalchemy import (
    String,
    Integer,
    Float,
    DateTime,
    Text,
    ForeignKey,
    Enum,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from llmlens.core.database import Base


class SentimentLabel(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    MIXED = "mixed"


class ComparisonType(str, enum.Enum):
    DIRECT = "direct"  # "X is better than Y"
    FEATURE = "feature"  # "X has better features in..."
    PRICE = "price"  # "X is more affordable"
    OVERALL = "overall"  # "Overall, X is recommended"
    NONE = "none"


class LLMResponse(Base):
    __tablename__ = "llm_responses"

    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[int] = mapped_column(ForeignKey("query_executions.id", ondelete="CASCADE"))
    run_number: Mapped[int] = mapped_column(Integer)
    provider: Mapped[str] = mapped_column(String(50))
    model: Mapped[str] = mapped_column(String(100))
    prompt: Mapped[str] = mapped_column(Text)
    response_text: Mapped[str] = mapped_column(Text)
    response_tokens: Mapped[int | None] = mapped_column(Integer)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    cost_usd: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    execution: Mapped["QueryExecution"] = relationship(back_populates="responses")
    mentions: Mapped[list["BrandMention"]] = relationship(
        back_populates="response", lazy="selectin"
    )


class BrandMention(Base):
    __tablename__ = "brand_mentions"

    id: Mapped[int] = mapped_column(primary_key=True)
    response_id: Mapped[int] = mapped_column(ForeignKey("llm_responses.id", ondelete="CASCADE"))
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id", ondelete="CASCADE"))
    mention_text: Mapped[str] = mapped_column(Text)
    position: Mapped[int | None] = mapped_column(Integer)  # 1-indexed position in list
    total_brands_mentioned: Mapped[int | None] = mapped_column(Integer)
    sentiment: Mapped[SentimentLabel] = mapped_column(
        Enum(SentimentLabel), default=SentimentLabel.NEUTRAL
    )
    sentiment_score: Mapped[float | None] = mapped_column(Float)
    context_snippet: Mapped[str | None] = mapped_column(Text)

    # Comparison-specific fields
    comparison_type: Mapped[ComparisonType] = mapped_column(
        Enum(ComparisonType), default=ComparisonType.NONE
    )
    comparison_winner: Mapped[bool | None] = mapped_column()  # True if this brand won
    comparison_positioning: Mapped[str | None] = mapped_column(String(100))  # e.g. "premium", "budget-friendly"
    compared_against_brand_ids: Mapped[str | None] = mapped_column(Text)  # JSON array of brand IDs
    decision_factors: Mapped[str | None] = mapped_column(Text)  # JSON array of factors

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    response: Mapped["LLMResponse"] = relationship(back_populates="mentions")
    brand: Mapped["Brand"] = relationship(back_populates="mentions")
