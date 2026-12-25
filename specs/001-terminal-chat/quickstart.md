# Quickstart: Terminal Chat (Module 1)

**Feature**: [spec.md](./spec.md)

## Prerequisites

- Windows, Python 3.11 (`py -3.11 --version`).
- `.env` in the project root with `GEMINI_API_KEY` set and `GEMINI_CHAT_MODEL=gemini-helium`
  (see `.env.example`). Only needed for real chats, not for tests.

## Setup (once)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Run the tests (offline, no key, no API usage)

```powershell
pytest                 # unit + contract tests, must all pass
pytest -m live         # optional: one real call to Gemini, uses 1 request
```

## Run the app

```powershell
python -m xophom
```

## Manual validation (uses about 15 real requests)

| # | Do | Expect | Proves |
|---|---|---|---|
| 1 | Say "My name is Sam", then 3 other messages, then "What is my name?" | it answers Sam | SC-002, history is resent |
| 2 | Watch the token line over those 5 messages | input tokens grow each turn | US2, why Module 4 exists |
| 3 | `/reset`, then "What is my name?" | it does not know | history really cleared |
| 4 | `/temp 0`, ask "Give me a name for a cat" 3 times | same or nearly the same answer | low temperature |
| 5 | `/temp 1.5`, ask the same 3 times | different answers | high temperature |
| 6 | `/models` | list of IDs, `gemini-helium` marked | US4 |
| 7 | Set `GEMINI_CHAT_MODEL=no-such-model`, restart, send "hi" | "not found" and "/models" | US5-2 |
| 8 | Turn Wi-Fi off, send "hi" | network error, app keeps running | US5-4 |
| 9 | Rename `.env` and start the app | "GEMINI_API_KEY missing", clean exit | US5-1 |

Write what you saw in steps 1, 2, 4 and 5 into `LEARNING_LOG.md`; that is the SC-007 evidence.
