"""Xophom's own error types for anything that goes wrong when talking to an LLM.

Every provider (Gemini now, Claude later, the fake in tests) translates its own errors into these,
so the chat logic only ever has to handle this one family. Messages must be safe to show the owner:
no API key and no stack trace.
"""

RATE_LIMITS = ("per_minute", "per_day")


class LLMError(Exception):
    """Base class: anything that went wrong while talking to the language model."""


class AuthError(LLMError):
    """The API key is missing, invalid or not allowed to use this model."""


class ModelNotFoundError(LLMError):
    """The configured model ID does not exist."""

    def __init__(self, model: str, message: str | None = None) -> None:
        self.model = model
        super().__init__(message or f"Model '{model}' was not found.")


class RateLimitError(LLMError):
    """A rate or quota limit was hit. `limit` says which one, or None if the provider did not say."""

    def __init__(self, limit: str | None = None, message: str | None = None) -> None:
        if limit is not None and limit not in RATE_LIMITS:
            raise ValueError(f"limit must be one of {RATE_LIMITS} or None, got {limit!r}")
        self.limit = limit
        super().__init__(message or "A rate limit was reached.")


class ProviderNetworkError(LLMError):
    """The provider could not be reached (no internet, DNS failure, timeout)."""


class ProviderError(LLMError):
    """Any other failure reported by the provider, including "input too long"."""
