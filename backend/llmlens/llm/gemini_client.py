"""Google Gemini LLM client."""

import time
from google import genai

from llmlens.core.config import get_settings
from llmlens.llm.base import BaseLLMClient, LLMResult


class GeminiClient(BaseLLMClient):
    provider = "gemini"
    default_model = "gemini-2.0-flash"
    available_models = ["gemini-2.0-flash", "gemini-2.0-flash-lite"]
    model_costs = {
        "gemini-2.0-flash": (0.10, 0.40),
        "gemini-2.0-flash-lite": (0.075, 0.30),
    }

    def __init__(self):
        settings = get_settings()
        self.client = genai.Client(api_key=settings.google_api_key)

    async def query(self, prompt: str, model: str | None = None, **kwargs) -> LLMResult:
        model = model or self.default_model
        start = time.perf_counter()

        response = await self.client.aio.models.generate_content(
            model=model,
            contents=prompt,
        )

        latency = int((time.perf_counter() - start) * 1000)
        usage = response.usage_metadata
        tokens = None
        cost = None
        if usage:
            tokens = (usage.prompt_token_count or 0) + (usage.candidates_token_count or 0)
            cost = self.estimate_cost(
                model, usage.prompt_token_count or 0, usage.candidates_token_count or 0
            )

        return LLMResult(
            text=response.text or "",
            model=model,
            provider=self.provider,
            tokens_used=tokens,
            latency_ms=latency,
            cost_usd=cost,
            raw_response=response,
        )
