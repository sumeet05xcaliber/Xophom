# Contract: LLM Provider

**Feature**: [../spec.md](../spec.md)

The chat logic talks to a language model only through this interface (FR-004). Every provider
(`FakeProvider` now, `GeminiProvider` now, a Claude provider later) MUST meet it. Types are defined in
[../data-model.md](../data-model.md).

## Interface

```python
class LLMProvider(Protocol):
    def chat(
        self,
        messages: list[Message],
        temperature: float | None,
        system_prompt: str | None,
    ) -> Reply: ...

    def list_models(self) -> list[str]: ...
```

### `chat`

- **Input**: the full conversation to send, oldest first, ending with a `"user"` message. `temperature` None
  means "use the provider default".
- **Output**: a `Reply` with the text, usage (counts may be None) and the model ID.
- **MUST NOT** change `messages`, keep its own history, print anything, or log the API key.
- **Raises** only the errors below.

### `list_models`

- **Output**: model IDs exactly as they must be written in settings (for Gemini, without the `models/`
  prefix), sorted.
- **Raises** only the errors below.

## Errors

All inherit from `LLMError`. Each has a short message that is safe to show to the owner (no key, no stack
trace).

| Error | Meaning | Extra fields |
|---|---|---|
| `AuthError` | key missing, invalid or not allowed | none |
| `ModelNotFoundError` | configured model ID does not exist | `model: str` |
| `RateLimitError` | a rate or quota limit was hit | `limit: "per_minute" \| "per_day" \| None` |
| `ProviderNetworkError` | could not reach the provider | none |
| `ProviderError` | any other provider failure, including "input too long" | none |

The chat session adds one of its own, `EmptyReplyError`, when a provider returns empty text.

## Contract tests

`tests/contract/test_provider_contract.py` runs the same checks against every provider that can run offline
(the fake, plus a second differently-configured fake to show SC-006):
- `chat` returns a `Reply` with non-empty text for a normal request.
- `chat` does not modify the list it was given.
- `list_models` returns a sorted list of strings.
- Each error type can be raised and is an `LLMError`.

The Gemini provider is checked by unit tests with a stand-in SDK client and by one opt-in live test
([../research.md](../research.md) R10).
