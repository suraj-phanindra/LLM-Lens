"""Query template and execution models."""

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from llmlens.core.database import Base


class QueryType(str, enum.Enum):
    COMPARISON = "comparison"
    RECOMMENDATION = "recommendation"
    WHICH_TO_CHOOSE = "which_to_choose"
    PROS_CONS = "pros_cons"
    BUYER_GUIDE = "buyer_guide"
    GENERAL = "general"


class ExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class QueryTemplate(Base):
    __tablename__ = "query_templates"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    template: Mapped[str] = mapped_column(Text)
    query_type: Mapped[QueryType] = mapped_column(Enum(QueryType), default=QueryType.GENERAL)
    variables: Mapped[str | None] = mapped_column(Text)  # JSON
    category: Mapped[str | None] = mapped_column(String(100))
    frequency_hours: Mapped[int] = mapped_column(Integer, default=24)
    runs_per_execution: Mapped[int] = mapped_column(Integer, default=30)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    executions: Mapped[list["QueryExecution"]] = relationship(
        back_populates="template", lazy="selectin"
    )


class QueryExecution(Base):
    __tablename__ = "query_executions"

    id: Mapped[int] = mapped_column(primary_key=True)
    template_id: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    prompt_text: Mapped[str] = mapped_column(Text)
    llm_provider: Mapped[str] = mapped_column(String(50))
    llm_model: Mapped[str] = mapped_column(String(100))
    status: Mapped[ExecutionStatus] = mapped_column(
        Enum(ExecutionStatus), default=ExecutionStatus.PENDING
    )
    total_runs: Mapped[int] = mapped_column(Integer, default=30)
    completed_runs: Mapped[int] = mapped_column(Integer, default=0)
    failed_runs: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    error_message: Mapped[str | None] = mapped_column(Text)

    template: Mapped["QueryTemplate | None"] = relationship(back_populates="executions")
    responses: Mapped[list["LLMResponse"]] = relationship(
        back_populates="execution", lazy="selectin"
    )
