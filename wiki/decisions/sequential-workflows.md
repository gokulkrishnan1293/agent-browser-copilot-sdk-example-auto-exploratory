# Decision: Sequential workflows, not parallel

**Context:** Initial design used `asyncio.gather()` to explore all discovered workflows simultaneously, each in its own browser session (`--session wf_0`, `--session wf_1`, etc.).

**Decision:** Changed to sequential — one workflow fully explored before the next starts.

**Why:**
- The app was single-window — multiple headed browser sessions opening at once was disorienting and hard to observe.
- Parallel sessions don't share state. For SPAs where workflows interact (add item in workflow 1, see it in workflow 2), sequential order matters.
- Simpler to debug — one thing happening at a time, one set of logs.
- agent-browser's daemon handles concurrent sessions but the overhead isn't worth it for exploration (vs. testing).

**Trade-off:** Slower total runtime. Acceptable — exploration is not a latency-critical task.
