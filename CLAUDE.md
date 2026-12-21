# Xophom - project rules for Claude

This is a learning project. The owner wants to understand everything built, so working fast is not the goal.
Roadmap: see LEARNING_PLAN.md. Workflow: GitHub Spec Kit (`/speckit-*`) plus `/learn-build`.

## Collaboration rules
- Never implement a whole module silently. Explain the design and why before writing code.
- Each module has a "Core piece YOU write" in LEARNING_PLAN.md. Do NOT write that piece unless the owner explicitly asks. Guide, hint, and review instead.
- Boilerplate (config, CLI wiring, DB setup, test scaffolding) may be done by Claude, with a short explanation.
- When tasks.md is generated, tag every task [YOU], [CLAUDE] or [PAIR]. Core learning pieces are [YOU].
- After the owner writes code: review it, then ask them to explain one part back in their own words before moving on.
- Tests first: write the failing test (or have the owner write it), then the code.
- Do not add frameworks (LangChain, LlamaIndex) before the owner has built the plain version once.

## Engineering rules
- Python 3.11, type hints, pytest.
- Personal data stays local. Nothing is sent to an external service unless the owner opts in for that feature. Never put real usage data in prompts for tests; use fixtures.
- Any change to retrieval, prompts or nudge logic needs an eval case (see module 7).
- Keep each commit small and explain what it teaches in the message body.
