"""Query execution engine with concurrency control."""

import asyncio
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.config import get_settings
from llmlens.core.database import async_session
from llmlens.core.logger import logger
from llmlens.llm.registry import get_llm_client
from llmlens.models.query import QueryExecution, ExecutionStatus
from llmlens.models.result import LLMResponse


class QueryRunner:
    """Runs queries across LLMs with concurrency control."""

    def __init__(self):
        settings = get_settings()
        self.semaphore = asyncio.Semaphore(settings.max_concurrent_llm_calls)

    async def _run_single(
        self,
        execution_id: int,
        run_number: int,
        provider: str,
        model: str,
        prompt: str,
    ) -> LLMResponse | None:
        """Execute a single LLM query with semaphore control."""
        async with self.semaphore:
            try:
                client = get_llm_client(provider)
                result = await client.query(prompt, model=model)

                return LLMResponse(
                    execution_id=execution_id,
                    run_number=run_number,
                    provider=provider,
                    model=model,
                    prompt=prompt,
                    response_text=result.text,
                    response_tokens=result.tokens_used,
                    latency_ms=result.latency_ms,
                    cost_usd=result.cost_usd,
                )
            except Exception as e:
                await logger.aerror(
                    "LLM query failed",
                    provider=provider,
                    model=model,
                    run=run_number,
                    error=str(e),
                )
                return None

    async def execute(
        self,
        execution_id: int,
        prompt: str,
        provider: str,
        model: str,
        num_runs: int = 30,
    ) -> dict:
        """Run a full query execution (N iterations)."""
        async with async_session() as db:
            # Mark execution as running
            result = await db.execute(
                select(QueryExecution).where(QueryExecution.id == execution_id)
            )
            execution = result.scalar_one_or_none()
            if not execution:
                return {"error": f"Execution {execution_id} not found"}

            execution.status = ExecutionStatus.RUNNING
            execution.started_at = datetime.now(timezone.utc)
            await db.commit()

        # Run all queries concurrently (bounded by semaphore)
        tasks = [
            self._run_single(execution_id, i + 1, provider, model, prompt)
            for i in range(num_runs)
        ]
        results = await asyncio.gather(*tasks)

        # Save results and update execution
        async with async_session() as db:
            completed = 0
            failed = 0
            for resp in results:
                if resp is not None:
                    db.add(resp)
                    completed += 1
                else:
                    failed += 1

            result = await db.execute(
                select(QueryExecution).where(QueryExecution.id == execution_id)
            )
            execution = result.scalar_one()
            execution.completed_runs = completed
            execution.failed_runs = failed
            execution.status = ExecutionStatus.COMPLETED if completed > 0 else ExecutionStatus.FAILED
            execution.completed_at = datetime.now(timezone.utc)

            await db.commit()

        await logger.ainfo(
            "Query execution completed",
            execution_id=execution_id,
            completed=completed,
            failed=failed,
        )

        return {
            "execution_id": execution_id,
            "completed": completed,
            "failed": failed,
            "status": "completed" if completed > 0 else "failed",
        }
