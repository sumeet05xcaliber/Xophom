# Xophom Constitution

## Core Principles

### I. Learning First
Xophom exists so its owner learns RAG, context engineering, agents, tool use/MCP and evals
by building them. The owner decides, task by task, who writes the code: the owner ([YOU]),
Claude ([CLAUDE]) or both ([PAIR]). The owner's choice always wins, and Claude MUST NOT
withhold code the owner asks for. Claude MAY suggest that the owner write the pieces marked
"suggested core piece" in LEARNING_PLAN.md, because those carry the main concept.
Whoever writes the code, Claude MUST explain any code it writes (what it does, why, and one
alternative), and a module is not complete until the owner can explain its main mechanism in
their own words and its "Done when" line is true.
Rationale: a finished repo the owner cannot explain has no value in an interview.

### II. Test-First (NON-NEGOTIABLE)
Tests MUST be written and seen failing before the code that makes them pass
(red, green, refactor). Every function with logic has a pytest unit test; every module that
crosses a boundary (database, vector store, LLM API, OS activity APIs) has an integration
test, and external services MUST be faked in unit tests. A task is not done while tests fail.
The tests themselves MUST be correct: each test states the expected behavior in plain words,
asserts a specific outcome (not just "no error"), covers at least one normal case, one edge
case and one failure case, and is seen failing for the right reason before the code is written.
The owner reviews and approves test cases before implementation, whoever wrote them.
Rationale: a wrong test gives false confidence, so tests are the proof the code works only if
they are right, and they keep AI-written code honest.

### III. Plain Version First
By default, each technique SHOULD first be built by hand with the standard library and a
minimal client (raw API calls, a hand-written retriever, a hand-written agent loop).
Frameworks such as LangChain or LlamaIndex MAY be adopted earlier when the owner chooses,
provided the owner can say what the framework does for them. Prefer the simplest design that
meets the spec (YAGNI); added complexity MUST be justified in the plan's complexity table.
Rationale: understanding comes from seeing the mechanism, not from calling a library.

### IV. Evals Gate AI Behavior
Evals are not required at the start. They begin when Module 3 (memory retrieval / RAG) begins: from then on, any
change to prompts, retrieval, chunking, context building or nudge logic MUST include or
update an eval case and record the score before and after. Before that point, the owner is
encouraged to jot down good questions and expected answers for later use. Eval cases are
stored in the repository using synthetic or anonymized data. A change that lowers an eval
score MUST be fixed or explicitly justified in the commit.
Rationale: "it seems better" is not evidence; measured results are the portfolio story.

### V. Local-First Privacy
Xophom stores personal behavior data. Raw activity data, databases and vector stores MUST stay
on the owner's machine and MUST be git-ignored; no cloud database or sync service is used.
The only data that may leave the machine is the minimum text an LLM call needs (for example
an aggregated daily summary, with window titles and other identifying details removed), and
only for a feature the owner has opted into. Where practical, a local model SHOULD be offered
as an alternative. Tests and examples MUST use fixtures, never real activity data. Secrets
live in environment files that are never committed.
Rationale: the repository is public and the data is the owner's private life.

## Technology & Data Constraints

- Language: Python 3.11 with type hints on all public functions; pytest for tests.
- Storage: SQLite for structured data (source of truth) and Chroma as the local vector store
  for embeddings, as recorded in DECISIONS.md (D1). Other vector stores may be compared in
  Module 3. No hosted databases without an amendment.
- LLM access: the Claude API, behind a thin wrapper so the provider can be swapped or faked.
- Explainability: every automated decision (nudge, skip, retrieval) MUST be logged with its
  inputs and a short reason, so the owner can debug and evaluate it.
- Platform: Windows first; OS-specific code is isolated behind an interface.

## Development Workflow

- Spec Kit order: constitution, specify, plan, tasks, implement. `/speckit-clarify` and
  `/speckit-analyze` are used when a spec is ambiguous or before implementing a large plan.
- Every task in tasks.md is tagged [YOU], [PAIR] or [CLAUDE]. Claude proposes the tags,
  suggesting [YOU] for concept-heavy pieces, and the owner can change any tag at any time.
- Learning runs alongside building. Each spec names the concepts it exercises (LLMs, context
  management, RAG, vector databases, agents, evals), the owner reads the matching resource in
  parallel, and modules MAY overlap rather than run strictly in order.
- One feature per branch, small commits, and commit messages that say what was learned.
- After each module, add an entry to LEARNING_LOG.md: what was built, what was confusing,
  and what to tell an interviewer.
- Claude does not commit or push unless the owner asks.

## Governance

This constitution supersedes other practices in the repository. The plan's "Constitution
Check" MUST be passed before implementation, and every review (including self-review)
verifies compliance with Principles I-V.

Amendments are made by editing this file through `/speckit-constitution`, stating the reason,
and updating the version below. Versioning follows semantic rules: MAJOR for removing or
redefining a principle, MINOR for adding a principle or materially expanding guidance, PATCH
for wording fixes. Runtime guidance for Claude lives in CLAUDE.md and MUST NOT contradict
this document; if they conflict, this constitution wins.

**Version**: 1.0.1 | **Ratified**: 2026-12-21 | **Last Amended**: 2026-12-21
