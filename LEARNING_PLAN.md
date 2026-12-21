# Xophom Learning Plan

Goal: learn LLMs, tool use, RAG and vector databases, context management, agents and evals by
**building** a companion that remembers what you tell it and speaks up when it matters.
Big picture and undecided ideas: VISION.md (draft). Visual flow: flow.html (open it in a browser).

Each module = learn it (short resource) -> build it (you, Claude, or both - your call per task) ->
prove it works (tests, and evals from Module 3).

Learning runs alongside building: read the resource for a topic while you build the feature that uses it.
Modules may overlap. Evals are not required until Module 3 begins, but jot down good test questions as you go.

Memory comes first. The PC activity tracker (Watcher) is NOT needed up front: we use your own typed chat and
a fake 30-day dataset, which is also better for evals because the right answers are known.

Status key: [ ] todo, [~] in progress, [x] done

## Module 1 - Chat + raw LLM call  [ ]
Resource: Karpathy, "Intro to Large Language Models" (1 hr).
Build: a terminal chat that keeps the conversation and calls the Claude API directly (no framework).
Show tokens used, cost, and what happens when you change temperature.
Suggested core piece (you decide who writes it): the raw API call and the message-history loop.
Done when: you can explain tokens, context window, temperature, and why the model forgets between calls.

## Module 2 - Memory write path (extraction + storage)  [ ]
Resource: Anthropic docs, tool use page (30 min).
Build: after each chat, the AI extracts structured notes (commitments with due dates, ideas, preferences,
feelings) using tool use / structured output. Commitments go in SQLite. Free-text memories are kept ready
for embedding in Module 3.
Suggested core piece (you decide who writes it): the extraction tool definition and the storage schema.
Done when: you say "apply to Google next week, I'm tired" and a commitment and a feeling are saved correctly.

## Module 3 - Memory read path: embeddings, vector DB, RAG  [ ]
Resource: pick ONE short RAG tutorial and build it, then adapt it.
Build: create the fake 30-day dataset. Embed memories with a local embedding model. Store them in a local
vector DB: Chroma, next to SQLite (decided, see DECISIONS.md D1). Run a small comparison against one
single-store option (pgvector or sqlite-vec) and record the result in DECISIONS.md. Retrieve the
top-k memories for a question and combine with exact SQLite lookups (open commitments).
Suggested core piece (you decide who writes it): chunking + embedding + top-k retrieval.
Done when: retrieval returns the right day or memory for 8 of 10 hand-written questions.
Evals start here: record the score, and every retrieval change updates it.

## Module 4 - Context management  [ ]
Resource: Anthropic, "Effective context engineering for AI agents" (20 min).
Build: a context builder that assembles the prompt for each turn (profile, open commitments, retrieved
memories, recent messages, current question) within a token budget, and summarizes old history.
Also memory upkeep: merge duplicates, replace facts that changed.
Suggested core piece (you decide who writes it): the budget/selection logic and the history summarizer.
Done when: you can show before/after prompts and say why each item is in or out.

## Module 5 - MCP (tools as a standard server)  [ ]
Resource: the MCP introduction and Python SDK quickstart (about 30 min; check the current docs).
Build: wrap the memory tools `search_memory`, `list_commitments`, `save_memory` in a small MCP server.
Connect Claude Code (or Claude Desktop) to it and ask about your own memory. Then write a minimal MCP
client so the agent in Module 6 can call the same tools.
Suggested core piece (you decide who writes it): one MCP tool on the server and the client call to it.
Done when: you can ask Claude Code "what did I say I'd do this week?" and it answers from your database,
and you can explain what MCP adds over plain function calling.

## Module 6 - The agent (when to speak)  [ ]
Resource: Anthropic, "Building effective agents" (20 min).
Build: the Xophom brain. Start with simple workflows (routing, prompt chaining), then one agent loop that
calls the memory tools (`save_memory`, `search_memory`, `list_commitments`) through the MCP server from
Module 5. On a schedule or trigger it decides: nudge,
suggest something interesting, ask a question, or stay quiet. Every decision is logged with its reason.
Suggested core piece (you decide who writes it): the decision step and the stop conditions.
Done when: it runs on a trigger and you can read why it chose each action.

## Module 7 - Evals  [ ]
Resource: one Hamel Husain post on evals (20 min).
Build: eval sets for retrieval (question -> expected memory) and for suggestions (relevant / irrelevant /
annoying), plus a script that scores each change. Include your feedback ("helpful / annoying") as data.
Suggested core piece (you decide who writes it): the eval cases and the scoring script.
Done when: you can say "reranking raised hit rate from X to Y."

## Later (order not decided)  [ ]
- Watcher: PC app/site tracker feeding the same memory (plain Python).
- More MCP servers: connect existing ones (calendar, notes) to the agent as extra tools.
- Routine learner and the weekly profile of you.
- Phone chat, then voice, then where it runs (PC, server or phone). See VISION.md.
- Privacy hardening: strip identifying details before any API call, optional local model.

## Learning log
Add one entry per module in LEARNING_LOG.md: what I built, what confused me, what I'd tell an interviewer.
