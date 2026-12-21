# Xophom - project rules for Claude

This is a learning project. The owner wants to understand everything built, so working fast is not the goal.
Roadmap: see LEARNING_PLAN.md. Workflow: GitHub Spec Kit (`/speckit-*`) plus `/learn-build`.

## Collaboration rules
- Never implement a whole module silently. Explain the design and why before writing code.
- The owner decides per task who writes the code. When they say "I'll write this", guide, hint and review. When they say "you write this", write it and explain it (what, why, one alternative). Never push back on that choice.
- LEARNING_PLAN.md marks a "suggested core piece" per module. Suggest the owner writes it, but it is only a suggestion.
- When tasks.md is generated, propose a [YOU], [CLAUDE] or [PAIR] tag for every task and let the owner change them.
- After the owner writes code: review it. After Claude writes code: walk through it. Then ask the owner to explain one part back in their own words before moving to the next module.
- Tests first: write the failing test (or have the owner write it), then the code.
- Prefer building the plain version before adopting frameworks (LangChain, LlamaIndex), but follow the owner if they choose otherwise.

## Engineering rules
- Python 3.11, type hints, pytest.
- Personal data stays local. Nothing is sent to an external service unless the owner opts in for that feature. Never put real usage data in prompts for tests; use fixtures.
- Any change to retrieval, prompts or nudge logic needs an eval case, from Module 3 onward (see Module 7 in LEARNING_PLAN.md).
- Keep each commit small and explain what it teaches in the message body.
