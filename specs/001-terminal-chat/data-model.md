# Data Model: Terminal Chat with a Raw LLM Call

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25

All of this lives in memory only (FR-003). Nothing is written to disk.

## Message

One turn in the conversation.

| Field | Type | Rules |
|---|---|---|
| `role` | `"user"` or `"assistant"` | only these two values |
| `text` | string | not empty |

Immutable (frozen dataclass).

## Usage

Token counts for one reply, as reported by the provider.

| Field | Type | Rules |
|---|---|---|
| `input_tokens` | int or None | None means the provider did not report it; otherwise ≥ 0 |
| `output_tokens` | int or None | same |

## Reply

What a provider returns for one call.

| Field | Type | Rules |
|---|---|---|
| `text` | string | may be empty; the session treats empty as an error (spec edge case) |
| `usage` | Usage | always present, counts may be None |
| `model` | string | the model ID that answered |

## Prices

| Field | Type | Rules |
|---|---|---|
| `input_per_mtok` | Decimal | ≥ 0, USD per million input tokens, default 0 |
| `output_per_mtok` | Decimal | ≥ 0, default 0 |

Cost of a reply = `estimate_cost(usage, prices)`, which returns a Decimal or None when a count is unknown
([research R7](./research.md)).

## Settings

Loaded once at start-up by `load_settings()` ([research R6](./research.md)).

| Field | Type | Rules |
|---|---|---|
| `provider` | string | currently only `"gemini"`; unknown value means a start-up error |
| `api_key` | string | required and not blank; never printed or logged (FR-014) |
| `model` | string | default `gemini-helium` |
| `prices` | Prices | from env, invalid numbers mean a start-up error |

## ChatSession

The conversation state and the rules for changing it.

| Field | Type | Rules |
|---|---|---|
| `provider` | LLMProvider | any object meeting [the provider contract](./contracts/llm-provider.md) |
| `history` | list of Message | ordered, alternates user then assistant |
| `temperature` | float or None | None = provider default; otherwise 0.0 ≤ t ≤ 2.0 |
| `system_prompt` | string | short fixed text |

### Behaviour of `send(text)`

```text
1. build request = history + [Message("user", text)]
2. reply = provider.chat(request, temperature, system_prompt)     # may raise a Xophom error
3. if reply.text is empty  -> raise EmptyReplyError, history unchanged
4. history += [Message("user", text), Message("assistant", reply.text)]
5. return reply
```

History only changes in step 4, after a successful reply. Any error in steps 2 or 3 leaves it untouched
(FR-012).

### Other operations

- `reset()`: history becomes empty; temperature is kept.
- `set_temperature(value)`: validates the range, raises `ValueError` and keeps the old value if invalid.

## State transitions

```text
          send ok                      send fails
 [history n] -------> [history n+2]   [history n] -----> [history n]  (unchanged)
          reset
 [any] ------------> [history 0]
```
