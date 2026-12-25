# Feature Specification: Terminal Chat with a Raw LLM Call

**Feature Branch**: `001-terminal-chat`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Terminal chat with a raw LLM call (Xophom Module 1). Build a small terminal chat program: the user types a message and gets a reply from an LLM. Goal is to learn how a raw LLM API works. Provider wrapper: all LLM calls go through one small wrapper so the provider (Gemini now, Claude later) can change without touching the rest of the code; provider, model name and API key come from .env, never from code. Message history: keep the conversation in a list and send the full history with every call so the model "remembers" within one session; it forgets when the program exits (expected). Token and cost display: after each reply show input tokens, output tokens and an estimated cost (computed from a configurable price; $0 on free tier). Temperature: user can set it with a /temp command (e.g. /temp 0.0) to compare repeatability. /models command lists models the API key can use with exact IDs. Errors: clear messages for missing key, unknown model, rate limit hit (say which limit, suggest waiting), network failure; never crash. Commands: /help, /reset (clear history), /quit. Tests: all tests use a fake LLM and never call the real API; real API only for manual experiments. Out of scope: streaming (word-by-word output), saving chats to disk, memory, tools, voice, UI."

## Purpose

This is Module 1 of Xophom, a learning project. The program itself is simple. Its job is to make the basics
of a language model visible to the owner: the model forgets between calls unless the history is resent,
every call is measured and billed in tokens, and temperature changes how repeatable the answers are.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Have a conversation in the terminal (Priority: P1)

The owner starts the program, types a message, and gets a reply. They keep chatting, and the model can refer
to earlier messages in the same session because the whole conversation is sent each time. When the program
closes, the conversation is gone.

**Why this priority**: This is the smallest useful version and the core lesson of the module: a model only
"remembers" what is sent to it.

**Independent Test**: Start the program with a fake model, send two messages, and check that the second call
contained both the first message and the first reply.

**Acceptance Scenarios**:

1. **Given** the program is running with valid settings, **When** the owner types "Hello", **Then** a reply
   from the model is shown.
2. **Given** the owner said "My name is Sam" earlier in the session, **When** they ask "What is my name?",
   **Then** the request sent to the model includes the earlier messages, in order.
3. **Given** a conversation is in progress, **When** the owner types `/reset`, **Then** the history is cleared
   and the next request contains only the new message.
4. **Given** the program is running, **When** the owner types `/quit`, **Then** the program ends cleanly.
5. **Given** the owner presses Enter on an empty line, **When** nothing was typed, **Then** no request is sent
   and the prompt appears again.

---

### User Story 2 - See tokens and cost for every reply (Priority: P2)

After every reply, the owner sees how many input tokens and output tokens the call used and an estimated
cost. As the conversation grows, they can watch the input tokens grow because the history is resent.

**Why this priority**: Tokens are how models are measured and billed. Seeing the numbers grow makes the
cost of resending history concrete, which prepares for context management in Module 4.

**Independent Test**: With a fake model that reports fixed token counts and a configured price, check that
the printed token counts and cost match the expected values.

**Acceptance Scenarios**:

1. **Given** a reply that used 120 input tokens and 40 output tokens, **When** the reply is shown, **Then**
   the line below it shows 120 input tokens, 40 output tokens and the cost worked out from the configured
   prices.
2. **Given** no prices are configured (free tier), **When** a reply is shown, **Then** the cost shows as 0.
3. **Given** the model did not report token counts, **When** a reply is shown, **Then** the counts show as
   unknown, and the program does not crash or invent numbers.

---

### User Story 3 - Change temperature and compare answers (Priority: P3)

The owner sets the temperature with a command such as `/temp 0` or `/temp 1.5`, asks the same question
several times, and compares how similar the answers are.

**Why this priority**: It turns the "sampling" idea from the Karpathy video into a hands-on experiment.

**Independent Test**: With a fake model, set `/temp 0.7` and check that the next request carries temperature
0.7; send an invalid value and check that it is rejected and the old value kept.

**Acceptance Scenarios**:

1. **Given** the program is running, **When** the owner types `/temp 0.2`, **Then** the program confirms the
   new value and every following request uses 0.2.
2. **Given** the owner types `/temp` with no value, **When** the command runs, **Then** the current
   temperature is shown.
3. **Given** the owner types `/temp abc` or a value outside the allowed range, **When** the command runs,
   **Then** a clear message explains the allowed range and the temperature does not change.

---

### User Story 4 - List the models the key can use (Priority: P3)

The owner types `/models` and sees the exact model IDs their API key can use, so they can copy the right one
into their settings.

**Why this priority**: Model names change often and display names differ from IDs. This removes guesswork.

**Independent Test**: With a fake provider that returns three model IDs, check that `/models` prints all
three exactly.

**Acceptance Scenarios**:

1. **Given** valid settings, **When** the owner types `/models`, **Then** a list of model IDs is shown and
   the currently configured model is marked.
2. **Given** the list cannot be fetched, **When** the owner types `/models`, **Then** a clear error is shown
   and the chat continues.

---

### User Story 5 - Clear errors instead of crashes (Priority: P2)

When something goes wrong, the owner gets a short message saying what happened and what to do next. The
program keeps running unless it cannot start at all.

**Why this priority**: Free-tier limits are tight (20 requests a day), so limit errors will happen in normal
use. A crash would lose the conversation.

**Independent Test**: Make the fake provider raise each kind of error and check the message shown, that the
program is still running, and that history is unchanged.

**Acceptance Scenarios**:

1. **Given** no API key is set, **When** the program starts, **Then** it says the key is missing, names the
   setting to fill in, and exits without a stack trace.
2. **Given** the configured model does not exist, **When** a message is sent, **Then** the error says the model
   was not found and suggests `/models`.
3. **Given** a rate limit is hit, **When** a message is sent, **Then** the error says a limit was reached,
   names which limit if the provider says so (per minute or per day), and suggests waiting.
4. **Given** the network is down, **When** a message is sent, **Then** a network error is shown and the
   owner can try again.
5. **Given** a call fails, **When** the error is shown, **Then** the failed message is not added to the
   history, so the next attempt starts from a clean state.

---

### Edge Cases

- A very long message or a long session: the request is still sent. If the provider rejects it as too long,
  that is shown as a clear error. Trimming history is left to Module 4.
- The model returns an empty reply: the program says the reply was empty and does not add it to history.
- The owner types an unknown command such as `/foo`: the program says it is unknown and points to `/help`.
- The owner presses Ctrl+C: the program ends cleanly, like `/quit`.
- A message that starts with `/` but is meant as text: out of scope; any line starting with `/` is a command.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The program MUST let the owner type messages in a terminal and show the model's reply.
- **FR-002**: The program MUST keep the conversation (owner messages and model replies, in order) for the
  current session and send the whole conversation with every request.
- **FR-003**: The conversation MUST NOT be saved anywhere; it is lost when the program exits.
- **FR-004**: All calls to the language model MUST go through one provider layer, so that switching provider
  needs a new provider piece and a settings change, with no change to the chat logic.
- **FR-005**: Provider name, model ID and API key MUST come from a local, git-ignored settings file or
  environment variables, never from the source code.
- **FR-006**: After every reply, the program MUST show input tokens, output tokens and an estimated cost.
- **FR-007**: Prices per million input and output tokens MUST be configurable in settings; when not set the
  cost MUST be 0.
- **FR-008**: The owner MUST be able to view and change the temperature with `/temp`; invalid values MUST be
  rejected without changing the current value.
- **FR-009**: The owner MUST be able to list available model IDs with `/models`, with the configured model
  marked.
- **FR-010**: The program MUST support `/help` (list commands), `/reset` (clear history) and `/quit` (exit).
- **FR-011**: The program MUST show a clear, specific message for: missing API key, unknown model, rate limit,
  network failure, and any other provider error. It MUST NOT show a stack trace to the owner.
- **FR-012**: After any failed call, the program MUST keep running (except for a missing key at start-up) and
  MUST leave the history as it was before the failed message.
- **FR-013**: Automated tests MUST use a fake model and MUST NOT call a real provider or need an API key.
- **FR-014**: The program MUST NOT print or log the API key.

### Key Entities

- **Message**: one turn in the conversation; has a role (owner or model) and text.
- **Conversation**: the ordered list of messages in the current session; lives only in memory.
- **Usage**: input token count, output token count and estimated cost for one reply.
- **Settings**: provider, model ID, API key, temperature (default), and prices per million tokens.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The owner can start the program and get a first reply in under 1 minute from a fresh terminal,
  following only the README steps.
- **SC-002**: In a session of 5 exchanges, the model correctly answers a question about something said in the
  first exchange (shows history is being resent).
- **SC-003**: 100% of replies show token counts (or "unknown") and a cost line.
- **SC-004**: All five error cases in User Story 5 show a clear message and none crashes the program.
- **SC-005**: The full automated test suite runs with no internet and no API key, and passes.
- **SC-006**: Switching to a different provider requires no change to the chat logic (checked by running the
  same chat tests against two fake providers).
- **SC-007**: After the module, the owner can explain in their own words why the model "remembers" within a
  session, why input tokens grow each turn, and what temperature 0 versus 1.5 did in their own experiment.

## Assumptions

- Single user (the owner) on their own Windows PC; no login or multi-user support.
- The first real provider is Gemini on the free tier with model `gemini-helium` (5 requests/min, 20/day),
  as recorded in DECISIONS.md D2. Only fake or non-private text is sent while on the free tier.
- Default temperature is the provider's default unless set; allowed range follows the provider (0 to 2 for
  Gemini).
- Replies are shown all at once when complete; streaming is out of scope.
- Out of scope: saving chats, long-term memory, tools, system prompts beyond a fixed short one, voice, any
  graphical UI, and trimming history.
- A Claude provider is not built in this module; FR-004 only makes it possible to add later.
