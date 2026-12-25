"""Tests for Xophom's own LLM error types (contracts/llm-provider.md, "Errors")."""

import pytest

from xophom.llm.errors import (
    AuthError,
    LLMError,
    ModelNotFoundError,
    ProviderError,
    ProviderNetworkError,
    RateLimitError,
)

ALL_ERROR_TYPES = [AuthError, ModelNotFoundError, RateLimitError, ProviderNetworkError, ProviderError]


# ---------- the family ----------


@pytest.mark.parametrize("error_type", ALL_ERROR_TYPES)
def test_every_error_is_an_llm_error(error_type):
    """Every specific error is a kind of LLMError, so the chat can catch them all in one place."""
    assert issubclass(error_type, LLMError)


def test_llm_error_is_a_normal_python_exception():
    """LLMError builds on Python's Exception, so raise/except work as usual."""
    assert issubclass(LLMError, Exception)


def test_catching_llm_error_also_catches_a_specific_error():
    """Normal case: code that catches LLMError also catches a RateLimitError."""
    with pytest.raises(LLMError):
        raise RateLimitError(limit="per_day")


# ---------- messages ----------


def test_error_message_is_kept():
    """The message given is exactly what str() shows to the owner."""
    error = AuthError("The API key was rejected")
    assert str(error) == "The API key was rejected"


# ---------- ModelNotFoundError ----------


def test_model_not_found_keeps_the_model_id():
    """The chat needs the model ID to say which model was not found."""
    error = ModelNotFoundError(model="no-such-model")
    assert error.model == "no-such-model"


def test_model_not_found_default_message_names_the_model():
    """Without a custom message, the default one still names the model (edge case)."""
    error = ModelNotFoundError(model="no-such-model")
    assert "no-such-model" in str(error)


def test_model_not_found_uses_custom_message_when_given():
    """A provider can pass its own clearer message."""
    error = ModelNotFoundError(model="x", message="Model x does not exist for this key")
    assert str(error) == "Model x does not exist for this key"


# ---------- RateLimitError ----------


@pytest.mark.parametrize("limit", ["per_minute", "per_day", None])
def test_rate_limit_keeps_which_limit(limit):
    """limit says which limit was hit, or None when the provider did not say."""
    error = RateLimitError(limit=limit)
    assert error.limit == limit


def test_rate_limit_defaults_to_unknown_limit():
    """With no arguments the limit is unknown (None) (edge case)."""
    assert RateLimitError().limit is None


def test_rate_limit_default_message_mentions_rate_limit():
    """The default message is still useful to the owner."""
    assert "rate limit" in str(RateLimitError()).lower()


def test_rate_limit_rejects_an_unknown_limit_name():
    """Only per_minute, per_day or None are allowed, to catch typos in providers (failure case)."""
    with pytest.raises(ValueError, match="limit"):
        RateLimitError(limit="per_hour")
