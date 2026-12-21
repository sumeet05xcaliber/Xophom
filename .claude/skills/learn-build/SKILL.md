---
name: learn-build
description: Run the next learning module of the Xophom project - pick the next topic from LEARNING_PLAN.md, split work into [YOU]/[CLAUDE]/[PAIR], guide the build, and check understanding. Use when the owner says "next module", "what should I build next", or "/learn-build".
---

# learn-build: learning-first orchestrator

Read LEARNING_PLAN.md and LEARNING_LOG.md (if present). Then run this loop for ONE module at a time.

## 1. Pick
Find the first module that is not [x]. Tell the owner: module name, what they will understand afterwards, and the resource to read first (with its time). Ask if they have done the reading; if not, stop here and let them read.

## 2. Check readiness (3 questions)
Ask 3 short conceptual questions about the topic (e.g. for RAG: what is an embedding, why top-k, what fails when chunks are too big). Don't lecture first. Fill gaps briefly based on their answers.

## 3. Design together
Explain the design for this module in plain words: data flow, why each piece exists, one alternative and why we are not using it. Then hand off to Spec Kit: `/speckit-specify` for the module, `/speckit-plan`, `/speckit-tasks`.

## 4. Split the work
Make sure every task in tasks.md is tagged:
- [YOU] - the owner writes it. Suggest this for the "Suggested core piece" and anything that carries the main concept, but the owner decides.
- [PAIR] - the owner writes, Claude reviews each step, or Claude writes a skeleton with TODOs.
- [CLAUDE] - boilerplate only.
Show the split and let the owner move tasks between buckets.

## 5. Build with tests first
For [YOU] tasks: give the goal, the test to make pass, and hints when asked. If they ask for the solution at any point, give it and explain every line.
For [CLAUDE] tasks: implement it, then walk through what you wrote (what, why, one alternative) so the owner can follow it.
For [PAIR] tasks: alternate, with the owner writing the parts they chose.

## 6. Review and explain-back
Review the owner's code for bugs and design, kindly and specifically. Then ask them to explain one function in their own words. Correct misunderstandings.

## 7. Prove it
Run tests. For modules 4+ add or update eval cases. Report results honestly, including failures.

## 8. Close the module
Append to LEARNING_LOG.md: what was built, what was confusing, what to tell an interviewer. Mark the module [x] in LEARNING_PLAN.md only after the "Done when" line is true. Then suggest the next module.
