"""Abstract base class for LLM clients."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class LLMResult:
    """Result from a single LLM query."""
    text: str
    model: str
    provider: str
    tokens_used: int | None = None
    latency_ms: int | None = None
    cost_usd: float | None = None
    raw_response: Any = None


class BaseLLMClient(ABC):
    """Abstract base for all LLM provider clients."""

    provider: str = ""
    default_model: str = ""
    available_models: list[str] = []

    # Cost per 1M tokens (input, output)
    model_costs: dict[str, tuple[float, float]] = {}

    @abstractmethod
    async def query(self, prompt: str, model: str | None = None, **kwargs) -> LLMResult:
        """Send a single query to the LLM."""
        ...

    async def query_batch(
        self, prompt: str, n: int = 30, model: str | None = None, **kwargs
    ) -> list[LLMResult]:
        """Send the same query n times. Default implementation runs sequentially."""
        results = []
        for _ in range(n):
            result = await self.query(prompt, model=model, **kwargs)
            results.append(result)
        return results

    def budget_model(self) -> str:
        """Return the cheapest model for analysis tasks."""
        if not self.model_costs:
            return self.default_model
        return min(self.model_costs, key=lambda m: sum(self.model_costs[m]))

    def estimate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost in USD for a query."""
        if model not in self.model_costs:
            return 0.0
        input_cost, output_cost = self.model_costs[model]
        return (input_tokens * input_cost + output_tokens * output_cost) / 1_000_000
