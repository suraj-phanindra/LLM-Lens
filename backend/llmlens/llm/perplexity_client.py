"""Perplexity LLM client (OpenAI-compatible API)."""

import time
from openai import AsyncOpenAI

from llmlens.core.config import get_settings
from llmlens.llm.base import BaseLLMClient, LLMResult


class PerplexityClient(BaseLLMClient):
    provider = "perplexity"
    default_model = "sonar"
    available_models = ["sonar", "sonar-pro"]
    model_costs = {
        "sonar": (1.00, 1.00),
        "sonar-pro": (3.00, 15.00),
    }

    def __init__(self):
        settings = get_settings()
        self.client = AsyncOpenAI(
            api_key=settings.perplexity_api_key,
            base_url="https://api.perplexity.ai",
        )

    async def query(self, prompt: str, model: str | None = None, **kwargs) -> LLMResult:
        model = model or self.default_model
        start = time.perf_counter()

        response = await self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 2048),
        )

        latency = int((time.perf_counter() - start) * 1000)
        usage = response.usage
        tokens = (usage.prompt_tokens + usage.completion_tokens) if usage else None
        cost = self.estimate_cost(
            model, usage.prompt_tokens or 0, usage.completion_tokens or 0
        ) if usage else None

        return LLMResult(
            text=response.choices[0].message.content or "",
            model=model,
            provider=self.provider,
            tokens_used=tokens,
            latency_ms=latency,
            cost_usd=cost,
            raw_response=response,
        )
