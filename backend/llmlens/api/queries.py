"""Query template and execution API routes."""

import asyncio
import json
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.database import get_db
from llmlens.core.exceptions import not_found
from llmlens.models.query import QueryTemplate, QueryExecution, QueryType
from llmlens.schemas.query import (
    QueryTemplateCreate,
    QueryTemplateResponse,
    QueryExecutionCreate,
    QueryExecutionResponse,
)
from llmlens.llm.registry import get_llm_client, list_providers
from llmlens.jobs.query_runner import QueryRunner

router = APIRouter(prefix="/queries", tags=["queries"])
runner = QueryRunner()


@router.get("/providers")
async def get_providers():
    """List available LLM providers and their models."""
    return list_providers()


# --- Templates ---

@router.get("/templates", response_model=list[QueryTemplateResponse])
async def list_templates(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(QueryTemplate).where(QueryTemplate.is_active == True).order_by(QueryTemplate.name)
    )
    templates = result.scalars().all()
    response = []
    for t in templates:
        response.append(QueryTemplateResponse(
            id=t.id,
            name=t.name,
            template=t.template,
            query_type=t.query_type.value,
            variables=json.loads(t.variables) if t.variables else None,
            category=t.category,
            frequency_hours=t.frequency_hours,
            runs_per_execution=t.runs_per_execution,
            is_active=t.is_active,
            created_at=t.created_at,
        ))
    return response


@router.post("/templates", response_model=QueryTemplateResponse, status_code=201)
async def create_template(
    template: QueryTemplateCreate,
    db: AsyncSession = Depends(get_db),
):
    db_template = QueryTemplate(
        name=template.name,
        template=template.template,
        query_type=QueryType(template.query_type),
        variables=json.dumps(template.variables) if template.variables else None,
        category=template.category,
        frequency_hours=template.frequency_hours,
        runs_per_execution=template.runs_per_execution,
    )
    db.add(db_template)
    await db.flush()
    await db.refresh(db_template)
    return QueryTemplateResponse(
        id=db_template.id,
        name=db_template.name,
        template=db_template.template,
        query_type=db_template.query_type.value,
        variables=template.variables,
        category=db_template.category,
        frequency_hours=db_template.frequency_hours,
        runs_per_execution=db_template.runs_per_execution,
        is_active=db_template.is_active,
        created_at=db_template.created_at,
    )


@router.delete("/templates/{template_id}", status_code=204)
async def delete_template(template_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(QueryTemplate).where(QueryTemplate.id == template_id))
    template = result.scalar_one_or_none()
    if not template:
        raise not_found(f"Template {template_id} not found")
    template.is_active = False
    await db.flush()


# --- Executions ---

async def _run_execution_background(execution_id: int, prompt: str, provider: str, model: str, num_runs: int):
    """Background task to run the query execution."""
    await runner.execute(execution_id, prompt, provider, model, num_runs)


@router.post("/execute", response_model=list[QueryExecutionResponse])
async def execute_query(
    request: QueryExecutionCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Start query executions across one or more LLM providers."""
    executions = []

    for provider_name in request.llm_providers:
        client = get_llm_client(provider_name)
        models = request.llm_models or [client.default_model]

        for model in models:
            execution = QueryExecution(
                template_id=request.template_id,
                prompt_text=request.prompt_text,
                llm_provider=provider_name,
                llm_model=model,
                total_runs=request.num_runs,
            )
            db.add(execution)
            await db.flush()
            await db.refresh(execution)

            # Schedule background execution
            background_tasks.add_task(
                _run_execution_background,
                execution.id,
                request.prompt_text,
                provider_name,
                model,
                request.num_runs,
            )

            executions.append(QueryExecutionResponse(
                id=execution.id,
                template_id=execution.template_id,
                prompt_text=execution.prompt_text,
                llm_provider=execution.llm_provider,
                llm_model=execution.llm_model,
                status=execution.status.value,
                total_runs=execution.total_runs,
                completed_runs=execution.completed_runs,
                failed_runs=execution.failed_runs,
                started_at=execution.started_at,
                completed_at=execution.completed_at,
                created_at=execution.created_at,
                error_message=execution.error_message,
            ))

    return executions


@router.get("/executions/{execution_id}", response_model=QueryExecutionResponse)
async def get_execution(execution_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(QueryExecution).where(QueryExecution.id == execution_id)
    )
    execution = result.scalar_one_or_none()
    if not execution:
        raise not_found(f"Execution {execution_id} not found")
    return QueryExecutionResponse(
        id=execution.id,
        template_id=execution.template_id,
        prompt_text=execution.prompt_text,
        llm_provider=execution.llm_provider,
        llm_model=execution.llm_model,
        status=execution.status.value,
        total_runs=execution.total_runs,
        completed_runs=execution.completed_runs,
        failed_runs=execution.failed_runs,
        started_at=execution.started_at,
        completed_at=execution.completed_at,
        created_at=execution.created_at,
        error_message=execution.error_message,
    )


@router.get("/executions", response_model=list[QueryExecutionResponse])
async def list_executions(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(QueryExecution).order_by(QueryExecution.created_at.desc()).limit(limit)
    )
    execs = result.scalars().all()
    return [
        QueryExecutionResponse(
            id=e.id,
            template_id=e.template_id,
            prompt_text=e.prompt_text,
            llm_provider=e.llm_provider,
            llm_model=e.llm_model,
            status=e.status.value,
            total_runs=e.total_runs,
            completed_runs=e.completed_runs,
            failed_runs=e.failed_runs,
            started_at=e.started_at,
            completed_at=e.completed_at,
            created_at=e.created_at,
            error_message=e.error_message,
        )
        for e in execs
    ]
