# Decision: Per-run output directories

**Context:** Initial output went to `output/report.md`, `output/graph.json`, `output/llm.log` — overwritten on every run.

**Decision:** Each run writes to `output/run_YYYYMMDD_HHMMSS/`.

**Why:**
- Compare runs across different URLs or model changes without losing history.
- Screenshots are run-scoped — `screenshots/` inside the run dir.
- `llm_logger.init(run_dir)` called once at startup sets the log path for that run.
- Zero config — automatic, no flags needed.
