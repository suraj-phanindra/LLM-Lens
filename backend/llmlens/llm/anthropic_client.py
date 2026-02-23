"""Anthropic LLM client."""

import time
from anthropic import AsyncAnthropic

from llmlens.core.config import get_settings
from llmlens.llm.base import BaseLLMClient, LLMResult


class AnthropicClient(BaseLLMClient):
    provider = "anthropic"
    default_model = "claude-haiku-4-5-20251001"
    available_models = ["claude-sonnet-4-6", "claude-haiku-4-5-20251001"]
    model_costs = {
        "claude-sonnet-4-6": (3.00, 15.00),
        "claude-haiku-4-5-20251001": (0.80, 4.00),
    }

    def __init__(self):
        settings = get_settings()
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    async def query(self, prompt: str, model: str | None = None, **kwargs) -> LLMResult:
        model = model or self.default_model
        start = time.perf_counter()

        response = await self.client.messages.create(
            model=model,
            max_tokens=kwargs.get("max_tokens", 2048),
            messages=[{"role": "user", "content": prompt}],
        )

        latency = int((time.perf_counter() - start) * 1000)
        tokens = (response.usage.input_tokens + response.usage.output_tokens) if response.usage else None
        cost = self.estimate_cost(
            model, response.usage.input_tokens or 0, response.usage.output_tokens or 0
        ) if response.usage else None

        text = ""
        for block in response.content:
            if hasattr(block, "text"):
                text += block.text

        return LLMResult(
            text=text,
            model=model,
            provider=self.provider,
            tokens_used=tokens,
            latency_ms=latency,
            cost_usd=cost,
            raw_response=response,
        )
