# Xophom Learning Plan

Goal: learn RAG, context engineering, agents, tools/MCP and evals by **building** each one into Xophom.
Each module = learn it (short resource) -> build the core yourself -> prove it works (tests/evals).

Status key: [ ] todo, [~] in progress, [x] done

## Module 0 - Data foundation (plain Python, no AI)  [ ]
Build: activity tracker (active window/app time) -> SQLite -> simple daily summary.
Why first: every later module needs real data about you.
Core piece YOU write: the event schema and the logger loop.
Done when: a day of real data is in SQLite and `pytest` passes for the summary logic.

## Module 1 - Fundamentals  [ ]
Resource: Karpathy, "Intro to Large Language Models" (1 hr).
Build: `hello_llm.py` - send one day's summary to the Claude API, print the reply, tokens used, and cost.
Core piece YOU write: the raw API call (no framework). Try different temperatures, observe.
Done when: you can explain tokens, context window, temperature, and why the model forgets between calls.

## Module 2 - Prompting + tool use  [ ]
Resource: Anthropic docs, tool use page (30 min with module 3).
Build: daily-plan prompt; tools `get_usage(date)`, `get_goals()`, `add_task()`.
Core piece YOU write: one tool definition + the tool-call loop.
Done when: the model calls a tool, you run it, and you return the result correctly.

## Module 3 - MCP  [ ]
Build: expose the tracker as a small MCP server so Claude Code can query your own data.
Core piece YOU write: one MCP tool.
Done when: you can ask Claude Code "how much time did I spend on Instagram yesterday?"

## Module 4 - RAG  [ ]
Resource: pick ONE short tutorial and build it, then adapt to Xophom.
Build: embed daily summaries, notes and goals into a vector DB; retrieve for questions like "why was last Tuesday unproductive?"
Core piece YOU write: chunking + embedding + top-k retrieval (no LangChain at first).
Done when: retrieval returns the right day for 8 of 10 hand-written questions (see module 7).

## Module 5 - Context engineering  [ ]
Resource: Anthropic, "Effective context engineering for AI agents" (20 min).
Build: a context builder that decides what goes into the prompt for a nudge (recent usage, goals, retrieved memories) within a token budget.
Core piece YOU write: the budget/selection logic and a summarizer for old history.
Done when: you can show before/after prompts and say why each item is in or out.

## Module 6 - Agents (the runtime orchestrator)  [ ]
Resource: Anthropic, "Building effective agents" (20 min).
Build: Xophom orchestrator. Start with simple workflows (routing, prompt chaining), then one agent loop that decides: check usage -> retrieve memory -> nudge or stay quiet.
Core piece YOU write: the routing decision and the stop conditions.
Done when: it runs on a schedule and every decision is logged with its reason.

## Module 7 - Evals  [ ]
Resource: one Hamel Husain post on evals (20 min).
Build: eval set for retrieval (question -> expected day) and for nudges (good/bad/unnecessary), plus a script that scores each change.
Core piece YOU write: the eval cases and the scoring script.
Done when: you can say "reranking raised hit rate from X to Y."
Note: start collecting eval cases from module 4 onward, don't wait.

## Learning log
Add one entry per module in LEARNING_LOG.md: what I built, what confused me, what I'd tell an interviewer.
