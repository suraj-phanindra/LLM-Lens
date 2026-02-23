"""LLM client registry -- factory for all provider clients."""

from llmlens.llm.base import BaseLLMClient
from llmlens.llm.openai_client import OpenAIClient
from llmlens.llm.anthropic_client import AnthropicClient
from llmlens.llm.gemini_client import GeminiClient
from llmlens.llm.perplexity_client import PerplexityClient
from llmlens.core.exceptions import LLMProviderError


_PROVIDERS: dict[str, type[BaseLLMClient]] = {
    "openai": OpenAIClient,
    "anthropic": AnthropicClient,
    "gemini": GeminiClient,
    "perplexity": PerplexityClient,
}

_instances: dict[str, BaseLLMClient] = {}


def get_llm_client(provider: str) -> BaseLLMClient:
    """Get or create a singleton LLM client for a provider."""
    if provider not in _PROVIDERS:
        raise LLMProviderError(provider, f"Unknown provider. Available: {list(_PROVIDERS.keys())}")

    if provider not in _instances:
        _instances[provider] = _PROVIDERS[provider]()

    return _instances[provider]


def list_providers() -> list[dict]:
    """List all available providers and their models."""
    return [
        {
            "provider": name,
            "models": cls.available_models,
            "default_model": cls.default_model,
        }
        for name, cls in _PROVIDERS.items()
    ]


def reset_clients() -> None:
    """Clear cached clients (useful for testing)."""
    _instances.clear()
