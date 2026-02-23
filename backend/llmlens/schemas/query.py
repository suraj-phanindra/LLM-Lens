"""Query schemas."""

from pydantic import BaseModel
from datetime import datetime


class QueryTemplateCreate(BaseModel):
    name: str
    template: str
    query_type: str = "general"
    variables: dict | None = None
    category: str | None = None
    frequency_hours: int = 24
    runs_per_execution: int = 30


class QueryTemplateResponse(BaseModel):
    id: int
    name: str
    template: str
    query_type: str
    variables: dict | None
    category: str | None
    frequency_hours: int
    runs_per_execution: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class QueryExecutionCreate(BaseModel):
    prompt_text: str
    llm_providers: list[str] = ["openai"]
    llm_models: list[str] | None = None
    num_runs: int = 30
    template_id: int | None = None


class QueryExecutionResponse(BaseModel):
    id: int
    template_id: int | None
    prompt_text: str
    llm_provider: str
    llm_model: str
    status: str
    total_runs: int
    completed_runs: int
    failed_runs: int
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    error_message: str | None

    model_config = {"from_attributes": True}
