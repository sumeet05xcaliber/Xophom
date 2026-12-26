"""Contract tests: every provider must behave the same way (contracts/llm-provider.md).

They run against two differently set-up fakes. If the chat logic works with both, it does not depend on
one provider's details (SC-006). The Gemini provider is checked separately with a stand-in SDK.
"""

import pytest

from xophom.llm.errors import (
    AuthError,
    LLMError,
    ModelNotFoundError,
    ProviderError,
    ProviderNetworkError,
    RateLimitError,
)
from xophom.llm.fake import FakeProvider
from xophom.llm.provider import LLMProvider
from xophom.llm.types import Message, Reply, Usage


@pytest.fixture(
    params=[
        lambda: FakeProvider(),
        lambda: FakeProvider(
            replies=["Bonjour"],
            model="other-fake",
            models=["zeta-model", "alpha-model"],
            usage=Usage(),
        ),
    ],
    ids=["default-fake", "other-fake"],
)
def provider(request):
    """Each test below runs once per provider set-up."""
    return request.param()


def a_conversation():
    return [
        Message(role="user", text="My name is Sam"),
        Message(role="assistant", text="Hi Sam"),
        Message(role="user", text="What is my name?"),
    ]


def test_provider_fits_the_interface(provider):
    """It has chat() and list_models(), so it counts as an LLMProvider."""
    assert isinstance(provider, LLMProvider)


def test_chat_returns_a_reply_with_text_and_model(provider):
    """Normal case: one call gives one Reply with some text and the model that answered."""
    reply = provider.chat(a_conversation(), temperature=None, system_prompt=None)
    assert isinstance(reply, Reply)
    assert reply.text != ""
    assert reply.model != ""


def test_chat_does_not_change_the_list_it_was_given(provider):
    """The provider must not edit the conversation; only the chat session may (edge case)."""
    messages = a_conversation()
    before = list(messages)
    provider.chat(messages, temperature=0.5, system_prompt="Be brief.")
    assert messages == before


def test_list_models_returns_sorted_strings(provider):
    """Model IDs come back as plain strings in alphabetical order."""
    models = provider.list_models()
    assert models == sorted(models)
    assert all(isinstance(model, str) for model in models)
    assert len(models) >= 1


@pytest.mark.parametrize(
    "error",
    [
        AuthError("bad key"),
        ModelNotFoundError(model="nope"),
        RateLimitError(limit="per_day"),
        ProviderNetworkError("offline"),
        ProviderError("something else"),
    ],
)
def test_chat_failures_are_llm_errors(error):
    """Failure case: whatever goes wrong, the caller gets an LLMError it can catch."""
    provider = FakeProvider(error=error)
    with pytest.raises(LLMError) as caught:
        provider.chat(a_conversation(), temperature=None, system_prompt=None)
    assert caught.value is error
