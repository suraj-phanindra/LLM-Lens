"""Monitoring service — orchestrates scheduled query execution and analysis."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.database import async_session
from llmlens.core.logger import logger
from llmlens.models.query import QueryTemplate, QueryExecution, ExecutionStatus
from llmlens.llm.registry import get_llm_client
from llmlens.llm.prompts import TEMPLATES_BY_TYPE, render_prompt
from llmlens.jobs.query_runner import QueryRunner
from llmlens.analysis.pipeline import AnalysisPipeline


class MonitoringService:
    """Manages the automated monitoring lifecycle."""

    def __init__(self):
        self.runner = QueryRunner()
        self.pipeline = AnalysisPipeline()

    async def run_due_templates(self) -> dict:
        """Find and run all query templates that are due for execution."""
        async with async_session() as db:
            result = await db.execute(
                select(QueryTemplate).where(QueryTemplate.is_active == True)
            )
            templates = result.scalars().all()

            executed = 0
            execution_ids = []

            for template in templates:
                # Check if due (simplified: always run if active)
                providers = ["openai", "anthropic", "gemini", "perplexity"]

                for provider_name in providers:
                    try:
                        client = get_llm_client(provider_name)
                        model = client.default_model

                        # Create execution record
                        execution = QueryExecution(
                            template_id=template.id,
                            prompt_text=template.template,
                            llm_provider=provider_name,
                            llm_model=model,
                            total_runs=template.runs_per_execution,
                        )
                        db.add(execution)
                        await db.flush()
                        await db.refresh(execution)

                        # Run queries
                        await self.runner.execute(
                            execution.id,
                            template.template,
                            provider_name,
                            model,
                            template.runs_per_execution,
                        )
                        execution_ids.append(execution.id)
                        executed += 1

                    except Exception as e:
                        await logger.aerror(
                            "Template execution failed",
                            template_id=template.id,
                            provider=provider_name,
                            error=str(e),
                        )

            await db.commit()

        # Run analysis on all executions
        analysis_result = {}
        if execution_ids:
            analysis_result = await self.pipeline.run(execution_ids)

        return {
            "templates_processed": len(templates),
            "executions_completed": executed,
            "analysis": analysis_result,
        }

    async def run_single_template(self, template_id: int) -> dict:
        """Run a single template manually across all providers."""
        async with async_session() as db:
            result = await db.execute(
                select(QueryTemplate).where(QueryTemplate.id == template_id)
            )
            template = result.scalar_one_or_none()
            if not template:
                return {"error": f"Template {template_id} not found"}

            execution_ids = []
            for provider_name in ["openai", "anthropic", "gemini", "perplexity"]:
                try:
                    client = get_llm_client(provider_name)
                    execution = QueryExecution(
                        template_id=template.id,
                        prompt_text=template.template,
                        llm_provider=provider_name,
                        llm_model=client.default_model,
                        total_runs=template.runs_per_execution,
                    )
                    db.add(execution)
                    await db.flush()
                    await db.refresh(execution)

                    await self.runner.execute(
                        execution.id,
                        template.template,
                        provider_name,
                        client.default_model,
                        template.runs_per_execution,
                    )
                    execution_ids.append(execution.id)
                except Exception as e:
                    await logger.aerror("Execution failed", provider=provider_name, error=str(e))

            await db.commit()

        if execution_ids:
            return await self.pipeline.run(execution_ids)
        return {"error": "No executions completed"}
