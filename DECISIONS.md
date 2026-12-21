# Xophom - Decisions

Short records of choices we have actually made, and why. Undecided ideas stay in VISION.md.
Format: decision, what it solves, alternatives, trade-offs, when to revisit.

---

## D1. Two stores: SQLite for exact data, Chroma for meaning search
Date: 2026-12-21. Status: decided.

### Decision
- **SQLite** is the source of truth for structured data: commitments (with due date and status), memory
  records (id, text, type, timestamps), the decision log, and feedback.
- **Chroma** (a local vector database) stores embeddings of memory text so we can search by meaning.
- Every memory has the same id in both. Chroma holds only the vector, the text and light metadata; SQLite
  holds the full record.

### What each one solves

| Question Xophom needs to answer | Store | Why |
|---|---|---|
| "Which commitments are open and due this week?" | SQLite | Exact filter on status and date. A wrong or missing row is a real bug. |
| "Mark 'apply to Google' as done." | SQLite | Reliable update of one row. |
| "How many nudges did I ignore this week?" | SQLite | Counting and grouping. |
| "I don't feel like doing anything. What did I say I wanted to do?" | Chroma | No exact keyword. Finds memories close in meaning (guitar idea, Google application). |
| "Why was last Tuesday a bad day?" | Chroma, then SQLite | Find similar days by meaning, then read the exact records. |
| "What helps me when I'm tired?" | Chroma | Search for related feelings and what worked. |

### Why not only a vector database (Chroma alone, or pgvector)
1. **Similarity search is approximate; commitments need to be exact.** Asking a vector index for "due this
   week" ranks by closeness of meaning, so it can miss an item or return an irrelevant one. Dates and status
   belong in exact queries.
2. **Updates and counts are awkward in a vector store.** Changing a status, deleting one memory cleanly,
   counting, grouping and joining are what SQL is built for.
3. **The vector index can be rebuilt, the records cannot.** If we change the embedding model, we re-embed
   everything from SQLite. If SQLite were not the source of truth, changing the model would be risky.
4. **It teaches the real design.** Most production systems pair a structured store with a vector index. Seeing
   why each exists is the point of the module, and it is a good interview answer.

### Why Chroma and not pgvector (single database) for now
- pgvector puts both in one Postgres database, which is a clean design and a legitimate choice.
- For us it adds a Postgres server to install, run and maintain on a personal PC, before we have learned
  retrieval itself. Chroma is `pip install` and runs inside our Python program with a folder on disk.
- Our data is small and single-user, so we get no benefit yet from a server database.
- Honest cost of our choice: two stores means **keeping them in sync**. If a write to one succeeds and the
  other fails, they disagree. Mitigation: write to SQLite first, then Chroma; if Chroma fails, mark the row
  "not indexed" and retry; a rebuild command re-creates Chroma from SQLite.

### Alternatives considered
- Postgres + pgvector (one store): see above, compare in Module 3.
- SQLite + sqlite-vec (one file, vector extension): attractive, but newer with less documentation.
- Qdrant local mode: closer to production vector DBs, more setup than Chroma.
- Chroma only, dates as metadata: simple, but weak for exact queries and updates.

### Revisit when
- Sync bugs cost more time than the setup of a single database would.
- The memory store grows large, or Xophom moves to a server or phone (see VISION.md), where Postgres with
  pgvector may be the better fit.
- In Module 3 we run a small comparison of Chroma against one single-store option and record the results here.

### Related
Constitution: Technology & Data Constraints. LEARNING_PLAN.md: Modules 2 and 3.
