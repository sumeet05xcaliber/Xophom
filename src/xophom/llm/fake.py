"""A pretend LLM provider for tests: no internet, no API key, fully predictable.

It returns scripted replies, records every request so tests can check what was sent, and can pretend to
fail with any LLMError. It fits the LLMProvider shape, so the chat logic cannot tell it from Gemini.
"""

from dataclasses import dataclass

from xophom.llm.errors import LLMError
from xophom.llm.types import Message, Reply, Usage


@dataclass(frozen=True)
class FakeCall:
    """What one chat() call was given, kept so tests can check it."""

    messages: list[Message]
    temperature: float | None
    system_prompt: str | None


class FakeProvider:
    """Stand-in for a real provider in tests."""

    def __init__(
        self,
        replies: list[str] | None = None,
        *,
        usage: Usage | None = None,
        model: str = "fake-model",
        models: list[str] | None = None,
        error: LLMError | None = None,
        list_models_error: LLMError | None = None,
    ) -> None:
        self._replies = list(replies) if replies is not None else ["Fake reply"]
        self._usage = usage if usage is not None else Usage(input_tokens=10, output_tokens=5)
        self._model = model
        self._models = sorted(models) if models is not None else [model]
        self._error = error
        self._list_models_error = list_models_error
        self.calls: list[FakeCall] = []

    def chat(
        self,
        messages: list[Message],
        temperature: float | None,
        system_prompt: str | None,
    ) -> Reply:
        # Record a copy first, so the record stays correct even if the caller changes its list later.
        self.calls.append(FakeCall(list(messages), temperature, system_prompt))
        if self._error is not None:
            raise self._error
        # Use replies in order; once only one is left, keep returning it.
        text = self._replies.pop(0) if len(self._replies) > 1 else self._replies[0]
        return Reply(text=text, usage=self._usage, model=self._model)

    def list_models(self) -> list[str]:
        if self._list_models_error is not None:
            raise self._list_models_error
        return list(self._models)
