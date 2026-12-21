# Xophom - Vision (DRAFT, NOT CONFIRMED)

> **Status: ambiguous on purpose.** This file records ideas and the direction we are leaning toward.
> Nothing here is a commitment. Anything marked **(?)** is undecided. When a decision is made, it moves
> out of this file into the constitution, DECISIONS.md, flow.html or a spec. Expect this file to change a lot.

## The big idea
A personal companion that knows you: what you do, what you say, how you tend to think and feel, and your
routines. It helps with day-to-day life, and it speaks first when it has a reason, for example when you
forget something, lose motivation, or could use a better idea for the evening.

Examples of the kind of thing it might say:
- "You said you wanted to apply to Google this week. Want to spend 20 minutes on it now?"
- "You've been on reels for an hour and you planned DSA. Shall we start with one easy problem?"
- "You sounded tired yesterday. Want to do something light today, like the guitar idea you mentioned?"

## Ideas under consideration (all tentative)

### What it knows
- **What you do (?)**: app and website usage from a tracker on the PC. Phone usage may come later (?).
- **What you say (?)**: conversations with it, from which it pulls out commitments, ideas, interests,
  preferences and how you were feeling.
- **Routines (?)**: patterns such as "most productive at night" or "Sundays are reels days", and notices
  when you break a pattern.
- **A profile of you (?)**: a readable text file describing your goals, what motivates you and what kind
  of nudges work. It is rewritten from behavior and chats, and you can read and correct it. We lean toward
  this over any hidden "personality model".

### What it does
- Remembers what you told it and brings it back at the right time (RAG over your own history (?)).
- Tracks open commitments and reminds you.
- Suggests something small or interesting when you don't feel like doing anything.
- Decides when to speak and when to stay quiet, and learns from "helpful / annoying" feedback (?).
- Asks about your mood or energy instead of guessing it from app usage (?).
- Adapts to your style over time through memory, the profile and feedback, not by training a model on you (?).

### How you talk to it (?)
- Possibly in stages: text on the PC first (terminal or window) (?), then a phone chat (Telegram or an app) (?),
  then voice (?).
- Voice: speak to it and hear it reply (speech-to-text and text-to-speech) (?). Fully later.

### Where it runs (?)
All open. Options being considered:
1. **Your PC only**, for now. Easiest, most private, and enough for learning.
2. **A server we rent or buy** that runs 24/7, with the phone as the interface.
3. **On the phone itself**, with a small local model. Most private, hardest, and models are weaker.
4. **A mix**: data and logic at home or on a server, the phone as the client.

The choice depends on cost, privacy, battery, how smart the model must be, and how much we want to learn.
Decide after the core works.

### Privacy (?)
- Current lean: raw data stays local; short summaries may be sent to the Claude API for now.
- Hardening later: remove identifying details before any API call, offer a local model option, encrypt
  stored data, possibly keep everything offline.
- Conversations and mood notes are more sensitive than app usage, so this needs real care before any
  server or phone version exists.

## How the learning goals fit (?)
The same learning path applies, with richer content:
LLM basics -> prompting and tool use -> MCP -> RAG and vector DBs -> context management -> agents -> evals.
Possible additions: memory extraction (saving what you say), a profile builder, a proactive engine
(deciding when to speak), and later speech.

## A possible first working version (?)
You chat, it remembers, and it later reminds you of something you said. That already feels like a
companion and needs little: chat input, memory storage, and one trigger. The PC tracker, routines,
profile and voice are layered on top later.

## Open questions
1. Where do you first talk to it: terminal or window on the PC, or a phone bot? (?)
2. Current lean: chat and memory first, PC tracker later (LEARNING_PLAN.md follows this). Still open (?).
3. Which vector database, which chat platform, which speech tools? (?)
4. Server, on-phone, or mix for the final version? (?)
5. How much should it speak proactively, and how do we stop it from becoming annoying? (?)
6. How do we measure that it is actually helping you? (?) (This feeds the evals module.)

## What is decided so far
Only these, and they live in the constitution and CLAUDE.md, not here:
- Build with GitHub Spec Kit, tests first.
- You decide per task who writes the code, and Claude always explains code it writes.
- Evals begin at Module 3 (memory retrieval / RAG).
- Personal data stays out of git and on the owner's machine, with minimal summaries to the API for now.
