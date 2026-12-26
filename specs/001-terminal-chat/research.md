# Research: Terminal Chat with a Raw LLM Call

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25

Each item lists the decision, why, and what else was considered. Facts about the Google SDK come from
its public docs as known at planning time. Task T-setup verifies them on the owner's machine before any
code depends on them (see "Verify at setup" at the end).

## R1. Which Gemini client to use

- **Decision**: Google's official Python SDK `google-genai` (`from google import genai`), version pinned at
  setup.
- **Rationale**: It is the current official SDK, it reports token usage on every response, it lists models,
  and it raises typed errors with HTTP status codes. Using the official SDK keeps the "raw call" visible
  while sparing us HTTP plumbing.
- **Alternatives considered**:
  - Plain HTTP with `httpx` against the REST API: the most "raw", but more code for auth, JSON shapes and
    errors with no extra learning for this module. Could be a stretch exercise.
  - The older `google-generativeai` package: superseded by `google-genai`.
  - LangChain: ruled out by Principle III (plain version first).

## R2. How a chat call looks in the SDK

- **Decision**: one call per turn: `client.models.generate_content(model=..., contents=[...], config=...)`.
  - `contents` is the whole history as a list of items with `role` `"user"` or `"model"` and the text.
  - `config` carries `temperature` and a short `system_instruction`.
  - The reply text is `response.text`; token counts are in `response.usage_metadata`
    (`prompt_token_count` = input, `candidates_token_count` = output). Thinking tokens
    (`thoughts_token_count`) are billed as output, so they are added to the output count.
- **Rationale**: This is the stateless API. Sending the full `contents` every turn is exactly the lesson of
  User Story 1.
- **Alternatives considered**: the SDK's `client.chats.create(...)` helper, which keeps history for you.
  Rejected because it hides the very thing this module teaches; it is mentioned in the walkthrough as
  "what the helper does for you".

## R3. Our role names versus Gemini's

- **Decision**: inside Xophom, roles are `"user"` and `"assistant"` (the common convention, also Claude's).
  The Gemini provider maps `"assistant"` to Gemini's `"model"`.
- **Rationale**: chat logic stays provider-neutral (FR-004); the Claude provider later needs no mapping.

## R4. Listing models

- **Decision**: `client.models.list()`; show each model's name with the `models/` prefix stripped, so what is
  printed is exactly what goes in `GEMINI_CHAT_MODEL`. Show only models that support text generation when
  the SDK exposes that, otherwise show all.
- **Rationale**: removes the display-name confusion seen in the AI Studio dashboard.

## R5. Error mapping

- **Decision**: the Gemini provider catches SDK and network errors and raises Xophom's own errors
  (see [contracts/llm-provider.md](./contracts/llm-provider.md)):

  | What happened | SDK signal | Xophom error |
  |---|---|---|
  | Rate or quota limit | HTTP 429 (`RESOURCE_EXHAUSTED`) | `RateLimitError` |
  | Model ID unknown | HTTP 404 (`NOT_FOUND`) | `ModelNotFoundError` |
  | Bad or missing key | HTTP 400/401/403 mentioning the key | `AuthError` |
  | Prompt too long / bad request | other HTTP 400 | `ProviderError` |
  | No connection, DNS, timeout | `httpx2.TransportError` (see Results below) | `ProviderNetworkError` |
  | Anything else from the provider | other SDK error | `ProviderError` |

- **Which limit was hit**: a 429 response may name the quota (for example text containing "PerDay" or
  "PerMinute"). The provider looks for these words and sets `RateLimitError.limit` to `"per_day"`,
  `"per_minute"` or `None`. If unknown, the message says "a rate limit" without guessing (spec US5-3).
- **Rationale**: chat logic and tests never see Google-specific errors, so the fake provider can raise the
  same errors and the Claude provider later maps to the same set.

## R6. Settings and secrets

- **Decision**: `python-dotenv` loads `.env` into the environment at start-up; one `load_settings()` function
  reads and validates everything:

  | Variable | Required | Default | Meaning |
  |---|---|---|---|
  | `LLM_PROVIDER` | no | `gemini` | which provider to build |
  | `GEMINI_API_KEY` | yes (for gemini) | none | the key |
  | `GEMINI_CHAT_MODEL` | no | `gemini-helium` | model ID |
  | `PRICE_INPUT_PER_MTOK` | no | `0` | USD per million input tokens |
  | `PRICE_OUTPUT_PER_MTOK` | no | `0` | USD per million output tokens |

- **Rationale**: FR-005 and Principle V (secrets only in git-ignored env files). Real environment variables
  win over `.env`, which is the dotenv default.
- **Alternatives considered**: reading `os.environ` by hand (fine, but dotenv saves parsing code);
  pydantic-settings (more than we need, Principle III).

## R7. Cost calculation

- **Decision**: `cost = input_tokens × input_price / 1,000,000 + output_tokens × output_price / 1,000,000`,
  using `Decimal` and shown to 6 decimal places. If a token count is unknown, the cost is shown as unknown.
- **Rationale**: prices are quoted per million tokens; `Decimal` avoids float rounding noise in tests.

## R8. Temperature

- **Decision**: default `None`, meaning "provider default" (not sent). `/temp X` accepts 0.0 to 2.0, the
  Gemini range; validation lives in chat logic, not the provider.
- **Rationale**: spec assumption; validation in one place is easy to test.

## R9. Terminal loop and testability

- **Decision**: the loop takes `input_fn` and `output_fn` as parameters (defaulting to `input` and `print`),
  so tests drive it with a list of lines and capture output. No terminal library.
- **Rationale**: keeps the terminal part thin and testable; Ctrl+C (`KeyboardInterrupt`) and end of input
  (`EOFError`) both exit cleanly.

## R10. Test layout and live calls

- **Decision**:
  - Unit tests use `FakeProvider` (no network, no key).
  - The Gemini provider's error mapping is unit-tested with a stand-in SDK client object that raises the SDK's
    error types, so no network is used.
  - One optional live test, marked `@pytest.mark.live`, is skipped unless run with `-m live` and a key is set.
- **Rationale**: Principle II needs an integration test at the LLM boundary; FR-013 needs the default suite
  to run offline. The live test is opt-in.

## R11. Packaging

- **Decision**: `src/` layout, `pyproject.toml`, a local virtual environment `.venv` (already git-ignored),
  run with `python -m xophom`.
- **Rationale**: the `src/` layout catches import mistakes early; later modules add packages next to `llm/`
  and `chat/`.

## Verify at setup

Check on the owner's machine with the installed SDK version before writing code that depends on it:
1. Field names `usage_metadata.prompt_token_count` and `candidates_token_count`.
2. The error class names and the attribute holding the HTTP status code.
3. The network exception raised when offline.
4. The shape of `client.models.list()` items (name format, whether supported actions are listed).
Record any differences here and adjust the mapping table.

### Results (T002, 2026-12-25, checked offline by reading the installed code)

Installed: Python 3.11.5, `google-genai` 3.12.0, `python-dotenv` 1.2.4, `pytest` 9.2.0.

1. **Token fields: confirmed.** `response.usage_metadata.prompt_token_count` (input) and
   `candidates_token_count` (output). Also present: `thoughts_token_count` (thinking tokens, billed as output)
   and `total_token_count`. `response.text` exists. `GenerateContentConfig` has `temperature` and
   `system_instruction`.
2. **Errors: confirmed.** `google.genai.errors.APIError` with subclasses `ClientError` (4xx) and
   `ServerError` (5xx). The HTTP status is `error.code` (int); `error.status` holds the text status such as
   `RESOURCE_EXHAUSTED`, and `error.message` and `error.details` hold the rest.
3. **Network errors: changed.** The SDK uses **`httpx2`** (a fork of httpx), not `httpx`. Network failures
   raise `httpx2.TransportError` subclasses (`ConnectError`, `ConnectTimeout`, `ReadTimeout`). R5 maps
   `httpx2.TransportError` to `ProviderNetworkError`.
4. **Model list: confirmed.** `client.models.list()` returns a pager of `types.Model`; useful fields are
   `name` (with the `models/` prefix), `display_name` and `supported_actions` (filter on
   `"generateContent"`).
6. **Timeout (added in T028).** `HttpOptions(timeout=...)` is in milliseconds; with none, a stuck request
   waits forever. GeminiProvider sets 60 seconds and reports a timeout as `ProviderNetworkError`
   ("took too long").
5. **Retries: none by default.** The SDK can retry 408/429/5xx up to 5 times, but only when retry options are
   passed; with none it makes exactly one attempt. We pass none, so one message is one request.
