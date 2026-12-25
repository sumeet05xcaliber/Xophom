# Implementation Plan: Terminal Chat with a Raw LLM Call

**Branch**: `001-terminal-chat` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

A small terminal chat for Xophom's Module 1. The owner types messages, a `ChatSession` resends the whole
history to a language model on every turn, and each reply is followed by its token counts and cost. All
model access goes through one `LLMProvider` interface with two versions now: `GeminiProvider` (real,
Google's official `google-genai` SDK, model `gemini-helium`) and `FakeProvider` (for tests). Provider errors
are translated into Xophom's own error types so the chat never crashes. Settings come from `.env`. The
terminal loop is a thin layer over plain, testable Python. Details: [research.md](./research.md).

## Technical Context

**Language/Version**: Python 3.11, type hints on all public functions

**Primary Dependencies**: `google-genai` (Gemini SDK), `python-dotenv`; dev: `pytest`

**Storage**: none; conversation lives in memory only (FR-003)

**Testing**: pytest; unit and contract tests offline with `FakeProvider`; one opt-in live test (`-m live`)

**Target Platform**: Windows 10/11 terminal (PowerShell), should also work on macOS/Linux

**Project Type**: single-project CLI application (`python -m xophom`)

**Performance Goals**: not a concern; the model call dominates. Start-up under 2 seconds.

**Constraints**: free tier, 5 requests/min and 20/day on `gemini-helium`; test suite must run with no
network and no key; the API key is never printed or logged

**Scale/Scope**: one user, one session at a time; about 8 small source files and 8 test files

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | How this plan meets it | Status |
|---|---|---|
| I. Learning First | Small, separate pieces so the owner can pick what to write; `tasks.md` will tag each [YOU]/[CLAUDE]/[PAIR]. The suggested core piece (history + chat call in `ChatSession`) is isolated in one file. SC-007 checks the owner can explain it. | Pass |
| II. Test-First | Every logic file has a unit test written first; the LLM boundary has contract tests, a stand-in-SDK unit test and an opt-in live integration test; the provider is faked in unit tests. Test cases come from the spec's Given/When/Then and the owner approves them. | Pass |
| III. Plain Version First | Raw `generate_content` with our own history list, not the SDK's chat helper and not LangChain; standard library for the loop; only two runtime dependencies. | Pass |
| IV. Evals | Not required before Module 3. | N/A |
| V. Local-First Privacy | Nothing saved to disk; key only in git-ignored `.env`; FR-014 forbids printing it; free tier used only with fake or non-private text (D2); tests use fixtures. | Pass |
| Tech constraint: "Claude API behind a thin wrapper" | We use Gemini behind the same thin wrapper, as decided in DECISIONS.md D2 (free tier for about a month, then Claude). The wrapper is what the constraint protects, so the switch is one new provider file. | Pass, with note: suggest a PATCH amendment so the constitution's wording matches D2 |
| Tech constraint: decision logging | No automated decisions in this module (no nudges or retrieval). | N/A |
| Workflow: owner asks before commit/push | Plan artifacts are left uncommitted until the owner says so. | Pass |

**Post-design re-check (after Phase 1)**: still passes. The design adds no frameworks, no storage and no
extra layers beyond the provider interface, which FR-004 and FR-013 require.

## Project Structure

### Documentation (this feature)

```text
specs/001-terminal-chat/
├── spec.md              # what and why
├── plan.md              # this file
├── research.md          # Phase 0: decisions on SDK, errors, settings, cost, tests
├── data-model.md        # Phase 1: Message, Usage, Reply, Settings, ChatSession
├── quickstart.md        # Phase 1: setup, test, run, manual checks
├── contracts/
│   ├── llm-provider.md  # the provider interface and error types
│   └── cli-commands.md  # commands and required output
├── checklists/
│   └── requirements.md  # spec quality checklist
└── tasks.md             # Phase 2 (/speckit-tasks), not created yet
```

### Source Code (repository root)

```text
pyproject.toml                     # package, dependencies, pytest config and "live" marker

src/xophom/
├── __init__.py
├── __main__.py                    # python -m xophom -> cli.main()
├── settings.py                    # load_settings(): .env -> Settings, clear start-up errors
├── llm/
│   ├── __init__.py
│   ├── types.py                   # Message, Usage, Reply
│   ├── errors.py                  # LLMError and its subclasses
│   ├── provider.py                # LLMProvider protocol + build_provider(settings)
│   ├── fake.py                    # FakeProvider: scripted replies, records calls, can raise errors
│   └── gemini.py                  # GeminiProvider: role mapping, call, usage, error translation
├── chat/
│   ├── __init__.py
│   ├── session.py                 # ChatSession: history, temperature, send(), reset()
│   ├── cost.py                    # Prices, estimate_cost()
│   └── commands.py                # parse a line; run /help /reset /temp /models /quit
└── cli.py                         # run_loop(input_fn, output_fn); formatting; main()

tests/
├── unit/
│   ├── test_types.py
│   ├── test_cost.py
│   ├── test_settings.py
│   ├── test_session.py            # history resent, reset, temperature, history unchanged on error
│   ├── test_commands.py
│   ├── test_cli.py                # scripted input lines -> expected output, never crashes
│   └── test_gemini_provider.py    # stand-in SDK client: role mapping, usage, error translation
├── contract/
│   └── test_provider_contract.py  # same checks against two fakes (SC-006)
└── integration/
    └── test_gemini_live.py        # @pytest.mark.live, skipped by default
```

**Structure Decision**: single project with a `src/` layout. `llm/` is the provider boundary and will be
reused by every later module; `chat/` is this module's logic; `cli.py` is the only file that touches the
terminal. Later modules add packages such as `memory/` next to these.

### How the pieces fit

```text
 terminal  ->  cli.run_loop  ->  commands (if line starts with /)
                    |
                    v
              ChatSession.send(text)
                    |  history + new message
                    v
              LLMProvider.chat(...)   <- GeminiProvider (real)  or  FakeProvider (tests)
                    |
                    v
              Reply(text, usage)  ->  cost.estimate_cost  ->  cli prints reply + token line
```

## Suggested split (final tags are set in tasks.md, owner decides)

- **Suggested [YOU]**: `ChatSession.send()` and `reset()` (the history lesson), and `estimate_cost()`.
- **Suggested [PAIR]**: `GeminiProvider` (first real API call; we read the SDK together), `commands.py`.
- **Suggested [CLAUDE]**: project setup, `settings.py`, `types.py`, `errors.py`, `FakeProvider`, `cli.py`
  formatting, with a walkthrough of each.

## Complexity Tracking

No constitution violations. The provider interface and own error types are the minimum needed for FR-004
(swap provider) and FR-013 (fake in tests); no other abstraction is added.
