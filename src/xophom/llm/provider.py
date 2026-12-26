"""The shape every LLM provider must have (contracts/llm-provider.md).

The chat logic only talks to "something with chat() and list_models()". It never knows whether that is
Gemini, the fake used in tests, or Claude later. That is what lets us swap providers (FR-004) and test
without the real API (FR-013).
"""

from typing import Protocol, runtime_checkable

from xophom.llm.gemini import GeminiProvider
from xophom.llm.types import Message, Reply
from xophom.settings import Settings


@runtime_checkable
class LLMProvider(Protocol):
    """Anything with these two methods counts as a provider. No inheritance needed."""

    def chat(
        self,
        messages: list[Message],
        temperature: float | None,
        system_prompt: str | None,
    ) -> Reply:
        """Send the whole conversation (oldest first, ending with a user message) and return the reply.

        Must not change `messages`, keep its own history, print anything or log the API key.
        Raises only LLMError subclasses.
        """
        ...

    def list_models(self) -> list[str]:
        """Return the model IDs this key can use, sorted, exactly as written in settings."""
        ...


def build_provider(settings: Settings) -> LLMProvider:
    """Create the provider named in settings (LLM_PROVIDER)."""
    if settings.provider == "gemini":
        return GeminiProvider(api_key=settings.api_key, model=settings.model)
    raise ValueError(f"Unknown provider: {settings.provider}")
