---

description: "Task list for Module 1: terminal chat with a raw LLM call"
---

# Tasks: Terminal Chat with a Raw LLM Call

**Input**: Design documents from `/specs/001-terminal-chat/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Required. The constitution (Principle II) makes test-first non-negotiable. Every test task comes
before its code task, must be seen failing for the right reason, and its test cases are approved by the
owner before the code is written.

**Organization**: Tasks are grouped by user story so each story can be built and tested on its own.

## Format: `[ID] [P?] [Story] [Owner] Description`

- **[P]**: can run in parallel (different files, no dependency on unfinished tasks)
- **[Story]**: which user story the task belongs to (US1 to US5)
- **[Owner]**: who writes it. Claude writes all test files (owner's choice, 2026-12-26). **[YOU]** = Claude shows the code in chat in small pieces and explains every
  line and Python concept; the owner types it into the file, runs the tests, and Claude reviews it. **[CLAUDE]** = Claude
  writes and walks through it (what, why, one alternative). **[PAIR]** = written together. These are
  suggestions; the owner can change any tag at any time.
- Paths are from the repository root (single project, `src/` layout, see plan.md).

---

## Phase 1: Setup

**Purpose**: an installable, empty package with a working test runner, and the SDK facts checked.

- [x] T001 [CLAUDE] Create `pyproject.toml` (package `xophom`, Python 3.11, runtime deps `google-genai` and `python-dotenv`, dev extra `pytest`; pytest config with `testpaths = ["tests"]`, a `live` marker and `addopts = "-m 'not live'"`), plus empty packages `src/xophom/__init__.py`, `src/xophom/llm/__init__.py`, `src/xophom/chat/__init__.py` and folders `tests/unit/`, `tests/contract/`, `tests/integration/`
- [x] T002 [PAIR] Create `.venv` with Python 3.11, run `pip install -e ".[dev]"`, run `pytest` (expect "no tests ran"), then check the four "Verify at setup" items from research.md against the installed `google-genai` version with a throwaway script outside the repo, and record the findings in `specs/001-terminal-chat/research.md`

**Checkpoint**: `pytest` runs; SDK field names and error classes are confirmed.

---

## Phase 2: Foundational (blocks all user stories)

**Purpose**: the shared types, errors, provider interface, fake provider and settings.

- [x] T003 [P] [CLAUDE] Write failing tests in `tests/unit/test_types.py` for data-model.md `Message.role` (only `"user"`/`"assistant"`), `Message.text` (non-empty), `Message` being immutable, `Usage.input_tokens` and `Usage.output_tokens` (None allowed, negative rejected) and `Reply.text`, `Reply.usage`, `Reply.model`
- [x] T004 [YOU] Implement `Message`, `Usage`, `Reply` as frozen dataclasses with validation in `src/xophom/llm/types.py` until T003 passes
- [x] T005 [P] [CLAUDE] Write failing tests in `tests/unit/test_errors.py`: every error in contracts/llm-provider.md is an `LLMError`, `ModelNotFoundError.model` and `RateLimitError.limit` (`"per_minute"`, `"per_day"` or None) are kept, and `str(error)` gives the safe message
- [x] T006 [CLAUDE] Implement `LLMError`, `AuthError`, `ModelNotFoundError`, `RateLimitError`, `ProviderNetworkError`, `ProviderError` in `src/xophom/llm/errors.py` until T005 passes
- [x] T007 [CLAUDE] Define the `LLMProvider` protocol (`chat`, `list_models`) exactly as in contracts/llm-provider.md in `src/xophom/llm/provider.py` (no logic yet)
- [x] T008 [P] [CLAUDE] Write failing contract tests in `tests/contract/test_provider_contract.py`, parametrized over two differently-configured fakes (SC-006): `chat` returns a `Reply` with non-empty text, does not modify the list passed in; `list_models` returns a sorted list of strings; a fake configured with an error raises it. Fake-only helpers (scripted replies, recorded calls as copies, separate `/models` error) are tested in `tests/unit/test_fake_provider.py`
- [x] T009 [CLAUDE] Implement `FakeProvider` (scripted replies and usage, `calls` list recording `messages`/`temperature`/`system_prompt`, optional error to raise, fixed model list) in `src/xophom/llm/fake.py` until T008 passes
- [x] T010 [P] [CLAUDE] Write failing tests in `tests/unit/test_settings.py` (and `Prices` tests in `tests/unit/test_cost.py`), passing a dictionary of settings to `load_settings()` so the real `.env` is never read: data-model.md `Settings.api_key` missing or blank raises a settings error naming `GEMINI_API_KEY`; `Settings.model` defaults to `gemini-helium`; `Settings.provider` defaults to `gemini` and an unknown value is rejected; `Prices.input_per_mtok` and `Prices.output_per_mtok` default to 0, parse decimals, and reject negatives or text; `repr(settings)` does not contain the key (FR-014)
- [x] T011 [CLAUDE] Implement `Prices` (frozen dataclass) in `src/xophom/chat/cost.py` and `SettingsError`, `Settings`, `load_settings()` (calls `load_dotenv()`, then reads env vars from research.md R6) in `src/xophom/settings.py` until T010 passes

**Checkpoint**: types, errors, fake provider and settings all tested; user stories can start.

---

## Phase 3: User Story 1 - Have a conversation in the terminal (P1) 🎯 MVP

**Goal**: type a message, get a reply; the full history is resent every turn; `/reset`, `/quit`, `/help`.

**Independent Test**: with `FakeProvider`, send two messages and check the second request contained the
first message and first reply, in order.

### Tests for User Story 1 (write first, see them fail)

- [x] T012 [P] [US1] [CLAUDE] Write failing tests in `tests/unit/test_session.py` for data-model.md `ChatSession.history`, `ChatSession.provider` and `ChatSession.system_prompt`: first `send` passes exactly `[user msg]`; second `send` passes the 3 earlier-plus-new messages in order; history has 4 messages after two sends; `reset()` empties history and the next request holds only the new message; the system prompt is passed on every call; a provider error leaves history unchanged; an empty reply raises `EmptyReplyError` and leaves history unchanged
- [x] T013 [P] [US1] [CLAUDE] Write failing tests in `tests/unit/test_gemini_provider.py` with a stand-in SDK client object (no network): `"assistant"` is sent as role `"model"`, `"user"` stays `"user"`; temperature None is not sent and 0.7 is; the system prompt is passed as `system_instruction`; reply text, input and output tokens and model ID are mapped into `Reply`/`Usage`; missing usage gives None counts
- [x] T014 [P] [US1] [CLAUDE] Write failing tests in `tests/unit/test_commands.py`: a line starting with `/` is a command and anything else is a message; `/help` lists every command; `/reset` clears the session and says "cleared"; `/quit` signals exit and says "bye"; `/foo` says "unknown command" and mentions `/help`
- [x] T015 [P] [US1] [CLAUDE] Write failing tests in `tests/unit/test_cli.py` driving `run_loop` with a list of input lines and a captured output list, using `FakeProvider`: a message prints `xophom> ` and the reply; an empty or whitespace line sends nothing; `/quit` ends with exit code 0; `EOFError` and `KeyboardInterrupt` from the input function end cleanly

### Implementation for User Story 1

- [x] T016 [US1] [YOU] Implement `ChatSession.__init__`, `send()`, `reset()` and `EmptyReplyError` in `src/xophom/chat/session.py` following the `send` steps in data-model.md, until T012 passes (suggested core piece)
- [x] T017 [US1] [PAIR] Implement `GeminiProvider.chat()` (raw `generate_content` with the full history, role mapping, usage mapping; error mapping comes in US5) in `src/xophom/llm/gemini.py` and `build_provider(settings)` in `src/xophom/llm/provider.py`, until T013 passes
- [x] T018 [US1] [YOU] Implement line parsing and `/help`, `/reset`, `/quit` and unknown-command handling in `src/xophom/chat/commands.py` until T014 passes
- [x] T019 [US1] [CLAUDE] Implement `run_loop(session, input_fn, output_fn)` and `main()` in `src/xophom/cli.py` and `src/xophom/__main__.py` (start-up banner with provider and model), until T015 passes
- [x] T020 [US1] [YOU] Manual check with real Gemini: quickstart.md steps 1 and 3 (history remembered, then forgotten after `/reset`); note the result for LEARNING_LOG.md

**Checkpoint**: MVP works. A real chat remembers within a session and forgets on `/reset` and exit.

---

## Phase 4: User Story 2 - See tokens and cost for every reply (P2)

**Goal**: after every reply, show input tokens, output tokens and cost.

**Independent Test**: fake reply with 120 in / 40 out and set prices; the printed line matches the expected
numbers.

### Tests for User Story 2

- [x] T021 [P] [US2] [CLAUDE] Write failing tests in `tests/unit/test_cost.py` for `estimate_cost(usage, prices)` using data-model.md `Prices.input_per_mtok`, `Prices.output_per_mtok`, `Usage.input_tokens`, `Usage.output_tokens`: 120 in / 40 out at $1 and $5 per million gives exactly `Decimal("0.00032")`; zero prices give 0; either count None gives None; 0 tokens give 0
- [x] T022 [P] [US2] [CLAUDE] Add failing tests to `tests/unit/test_cli.py`: the line `[tokens in: 120 | out: 40 | cost: $0.000320]` follows the reply; unknown counts show `?` for the count and the cost

### Implementation for User Story 2

- [x] T023 [US2] [YOU] Implement `estimate_cost()` with `Decimal` in `src/xophom/chat/cost.py` until T021 passes
- [x] T024 [US2] [CLAUDE] Print the token and cost line after each reply in `src/xophom/cli.py` (using `Settings.prices`) until T022 passes
- [x] T025 [US2] [YOU] Manual check: quickstart.md step 2, watch input tokens grow over 5 messages; note the numbers for LEARNING_LOG.md

**Checkpoint**: every reply shows tokens and cost.

---

## Phase 5: User Story 5 - Clear errors instead of crashes (P2)

**Goal**: every failure gives a short, specific message and the chat keeps going with history unchanged.

**Independent Test**: make `FakeProvider` raise each error type; check the message, that the loop continues,
and that history is unchanged.

### Tests for User Story 5

- [x] T026 [P] [US5] [CLAUDE] Add failing tests to `tests/unit/test_gemini_provider.py`: the stand-in client raising the SDK's 429 error gives `RateLimitError` with `limit` `"per_day"` when the message mentions PerDay, `"per_minute"` for PerMinute, else None; 404 gives `ModelNotFoundError` with the model ID; 400/401/403 about the key give `AuthError`; another 400 gives `ProviderError`; a network exception gives `ProviderNetworkError`; no error message contains the API key
- [x] T027 [P] [US5] [CLAUDE] Add failing tests to `tests/unit/test_cli.py` for every row of the error table in contracts/cli-commands.md (message contents, loop keeps running, history length unchanged), and for start-up: `main()` with no `GEMINI_API_KEY` prints a message naming it, returns exit code 1, and prints no traceback

### Implementation for User Story 5

- [x] T028 [US5] [CLAUDE] Implement error translation in `src/xophom/llm/gemini.py` (research.md R5) until T026 passes
- [x] T029 [US5] [CLAUDE] Catch `LLMError` and `EmptyReplyError` in `run_loop` and `SettingsError` in `main()` in `src/xophom/cli.py`, with the messages from contracts/cli-commands.md, until T027 passes
- [x] T030 [US5] [CLAUDE] Manual check: quickstart.md steps 7, 8 and 9 (wrong model, Wi-Fi off, missing key)

**Checkpoint**: no stack traces; every error case is handled.

---

## Phase 6: User Story 3 - Change temperature and compare answers (P3)

**Goal**: `/temp` shows or sets the temperature; invalid values are rejected.

**Independent Test**: with `FakeProvider`, `/temp 0.7` makes the next request carry 0.7; `/temp abc` keeps
the old value.

### Tests for User Story 3

- [ ] T031 [P] [US3] [CLAUDE] Add failing tests to `tests/unit/test_session.py` for data-model.md `ChatSession.temperature`: starts as None; `set_temperature(0)` and `set_temperature(2)` are accepted; `-0.1`, `2.1` raise `ValueError` and keep the old value; the next `send` passes the set value to the provider
- [ ] T032 [P] [US3] [PAIR] Add failing tests to `tests/unit/test_commands.py`: `/temp` shows the current value or "default"; `/temp 0.7` confirms with "0.7"; `/temp abc` and `/temp 3` mention the range "0" and "2" and change nothing

### Implementation for User Story 3

- [ ] T033 [US3] [YOU] Implement `ChatSession.set_temperature()` in `src/xophom/chat/session.py` until T031 passes
- [ ] T034 [US3] [PAIR] Implement `/temp` in `src/xophom/chat/commands.py` until T032 passes
- [ ] T035 [US3] [YOU] Manual check: quickstart.md steps 4 and 5 (same question 3 times at `/temp 0` and at `/temp 1.5`); write what changed in LEARNING_LOG.md

**Checkpoint**: temperature experiment done.

---

## Phase 7: User Story 4 - List the models the key can use (P3)

**Goal**: `/models` prints exact model IDs with the current one marked.

**Independent Test**: a fake with three model IDs; `/models` prints all three and marks the configured one
with `*`.

### Tests for User Story 4

- [ ] T036 [P] [US4] [PAIR] Add failing tests to `tests/unit/test_gemini_provider.py`: `list_models()` strips the `models/` prefix, returns IDs sorted, and maps errors as in T026
- [ ] T037 [P] [US4] [PAIR] Add failing tests to `tests/unit/test_commands.py`: `/models` prints each ID on its own line, marks `Settings.model` (data-model.md) with `*`, and on an `LLMError` prints the error and keeps running

### Implementation for User Story 4

- [ ] T038 [US4] [PAIR] Implement `GeminiProvider.list_models()` in `src/xophom/llm/gemini.py` until T036 passes
- [ ] T039 [US4] [PAIR] Implement `/models` in `src/xophom/chat/commands.py` until T037 passes
- [ ] T040 [US4] [YOU] Manual check: quickstart.md step 6

**Checkpoint**: all five user stories work.

---

## Phase 8: Polish & Cross-Cutting

- [ ] T041 [P] [CLAUDE] Write the opt-in live test in `tests/integration/test_gemini_live.py` (`@pytest.mark.live`, skipped when `GEMINI_API_KEY` is not set): one real `chat` call returns non-empty text and token counts; run it once with `pytest -m live`
- [ ] T042 [P] [CLAUDE] Add "Run Module 1" steps (setup, `pytest`, `python -m xophom`) to `README.md` so SC-001 can be met from the README alone
- [ ] T043 [YOU] Run the full quickstart.md check list, run `pytest` with Wi-Fi off (SC-005), and confirm all success criteria in spec.md
- [ ] T044 [YOU] Create `LEARNING_LOG.md` with the Module 1 entry: what was built, what was confusing, the results from T020/T025/T035, and how you would explain "why the model remembers" and "what temperature does" to an interviewer (SC-007)
- [ ] T045 [PAIR] Optional: amend the constitution (PATCH) with `/speckit-constitution` so "Claude API behind a thin wrapper" matches DECISIONS.md D2 (free-tier provider first, Claude later)

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)**: none.
- **Foundational (Phase 2)**: needs Setup. Blocks all stories.
- **US1 (Phase 3)**: needs Foundational. This is the MVP.
- **US2, US5 (Phases 4 and 5)**: need US1's `session.py` and `cli.py` to exist; independent of each other.
- **US3, US4 (Phases 6 and 7)**: need US1's `commands.py`; independent of each other and of US2/US5.
- **Polish (Phase 8)**: after the stories you want done.

### Within each story

- Tests first, seen failing for the right reason, test cases approved by the owner.
- Then the code until the tests pass, then the manual check.
- Commit after each test-plus-code pair, with what it teaches in the message body.

### Task dependencies worth knowing

- T004 before T008/T009 (the fake returns `Reply`); T006 before T009 (the fake raises errors).
- T011 before T017 (the provider needs settings) and before T019 (`main()` loads settings).
- T016 before T018 (`/reset` calls `session.reset()`) and before T019.
- T026/T028 and T036/T038 edit the same files as T013/T017, so they run after them, not in parallel.

## Parallel Example: User Story 1

The four test tasks touch different files and can be written in any order or at the same time:

```text
T012 tests/unit/test_session.py        [CLAUDE]
T013 tests/unit/test_gemini_provider.py [PAIR]
T014 tests/unit/test_commands.py       [PAIR]
T015 tests/unit/test_cli.py            [CLAUDE]
```

A practical order for one person: T012 then T016 (session, the core lesson), then T013 then T017 (first real
call), then T014/T018, then T015/T019, then T020.

## Implementation Strategy

### MVP first

1. Phase 1 and Phase 2.
2. Phase 3 (US1) and the manual check in T020.
3. Stop and look: you can chat with Gemini and see the history trick working.

### Then, one story at a time

4. US2 (tokens), then US5 (errors), then US3 (temperature), then US4 (models).
5. Each one adds value without breaking the earlier ones; the full test suite runs after each.
6. Polish, learning log, merge the branch into `main`.

## Summary of suggested owners

| Owner | Tasks | Count |
|---|---|---|
| [YOU] | T004, T016, T020, T023, T025, T030, T033, T035, T040, T043, T044 | 11 |
| [PAIR] | T002, T013, T014, T017, T018, T026, T028, T032, T034, T036, T037, T038, T039, T045 | 14 |
| [CLAUDE] | T001, T003, T005-T012, T015, T019, T021, T022, T024, T027, T029, T031, T041, T042 | 20 |

## Notes

- Tests never call the real API (FR-013); only T020, T025, T030, T035, T040, T041 and T043 use real requests.
- Never put real personal text in tests or in free-tier chats (constitution V, DECISIONS.md D2).
- Stop at any checkpoint to check that story on its own.
