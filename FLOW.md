# Xophom - How We Build It

Three views: what Xophom does when running, how we build each feature, and the order of modules.
Numbering matches LEARNING_PLAN.md. Undecided ideas live in VISION.md.

## 1. Runtime flow (what Xophom does)

```mermaid
flowchart TD
    YOU[You chat: terminal now, phone and voice later] --> CH[Chat loop<br/>Module 1]
    CH --> EX[Memory extraction<br/>tool use / structured output<br/>Module 2]

    EX -->|commitments, due dates| SQL[(SQLite<br/>exact data)]
    EX -->|ideas, feelings, summaries| EMB[Embed with local model<br/>Module 3]
    EMB --> VDB[(Local vector DB<br/>search by meaning)]

    TRIG[Trigger: timer, you say something,<br/>deadline near] --> BR

    subgraph BR[Agent brain: Module 5]
        Q[Build the question] --> RET[Retrieve<br/>Module 3]
        RET --> CTX[Assemble context within token budget<br/>profile + commitments + memories +<br/>recent messages: Module 4]
        CTX --> LLM[LLM with tools:<br/>search_memory, list_commitments,<br/>save_memory]
        LLM --> DEC{Decide}
    end

    VDB --> RET
    SQL --> RET
    SQL --> CTX

    DEC -->|nudge / suggest / ask| OUT[Message to you]
    DEC -->|stay quiet| LOG
    OUT --> FB[Your feedback:<br/>helpful / annoying]
    OUT --> LOG[(Decision log with reasons)]
    FB --> LOG

    LOG --> EVAL[Evals: Module 6<br/>retrieval hit rate, suggestion quality]
    VDB --> EVAL
```

Reading it: what you say is chatted, extracted into notes, and stored twice: exact things (commitments)
in SQLite, meaning-searchable things in the vector DB. When something triggers the brain, it retrieves
memories, builds a context that fits the token budget, lets the AI call tools, and decides what to do.
Every decision is logged with a reason, and evals measure whether it is any good.

Later inputs (not now): the PC Watcher, routine learner, profile of you, phone, voice.

## 2. Build flow (how we build each feature)

```mermaid
flowchart TD
    R[Read the resource for the topic<br/>in parallel] --> LB["/learn-build<br/>pick module, 3 concept questions"]
    LB --> SP["/speckit-specify<br/>what and why, no code"]
    SP --> CL{Ambiguous?}
    CL -->|yes| CLR["/speckit-clarify"]
    CL -->|no| PL
    CLR --> PL["/speckit-plan<br/>design + Constitution Check"]
    PL --> TK["/speckit-tasks<br/>tag each [YOU] [PAIR] [CLAUDE]"]
    TK --> TS[Write test cases first<br/>you review and approve them]
    TS --> RED[Run tests: see them FAIL<br/>for the right reason]
    RED --> IMP["Implement (you / Claude / together)<br/>Claude explains code it writes"]
    IMP --> GREEN[Tests pass]
    GREEN --> AN["/speckit-analyze<br/>(optional, before big builds)"]
    GREEN --> EXP[Explain-back: you explain<br/>the main mechanism in your words]
    EXP --> EVL{Module 3 or later?}
    EVL -->|yes| EVS[Add or update eval case<br/>record score before and after]
    EVL -->|no| LOGM
    EVS --> LOGM[LEARNING_LOG.md entry]
    LOGM --> CM[Commit on feature branch<br/>push when you say so]
    CM --> NEXT[Next module]
```

Rules that apply at every step are in `.specify/memory/constitution.md` (tests first, privacy,
evals from Module 3, you decide who writes code) and `CLAUDE.md`.

## 3. Module order and dependencies

```mermaid
flowchart LR
    M1[1. Chat + raw LLM call] --> M2[2. Memory write:<br/>extraction + SQLite]
    M2 --> M3[3. Memory read:<br/>embeddings, vector DB, RAG<br/>+ fake 30-day dataset]
    M3 --> M4[4. Context management]
    M4 --> M5[5. Agent: when to speak]
    M3 --> M6[6. Evals]
    M5 --> M6
    M6 -.->|improve using scores| M3
    M6 -.-> M4
    M6 -.-> M5
    M5 --> LATER[Later: Watcher, MCP, routines and profile,<br/>phone, voice, where it runs]
```

Modules can overlap: read for Module 2 while building Module 1. Evals begin at Module 3 and then
guide improvements to retrieval, context and the agent.

## 4. What "done" looks like for every module
- Tests pass, and you reviewed the test cases.
- You can explain the main mechanism without looking at the code.
- The "Done when" line in LEARNING_PLAN.md is true.
- LEARNING_LOG.md has an entry: what was built, what confused you, what to say in an interview.
- From Module 3: eval score recorded.

## 5. Why memory first, not the Watcher
The learning value is in memory, retrieval, context and the agent. We do not need real activity data to
build them: your own typed chat plus a fake 30-day dataset is enough, and the fake data has known answers,
which makes evals possible. The Watcher becomes one more source feeding the same memory later.
