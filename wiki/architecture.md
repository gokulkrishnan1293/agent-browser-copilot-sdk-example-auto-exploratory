# Architecture

## File map

| File | Lines | Role |
|---|---|---|
| `main.py` | ~90 | Entry point — run dir, browser open/close, discovery, workflow loop |
| `explorer.py` | ~110 | Per-workflow exploration loop, screenshots, error detection |
| `reasoner.py` | ~80 | All LLM calls — `discover()` and `ask()` |
| `browser.py` | ~70 | `agent-browser` CLI wrapper + HUD overlay + async page state |
| `reporter.py` | ~75 | Writes `report.md` and `graph.json` |
| `models.py` | ~45 | `PageNode`, `FlowEdge`, `AppGraph` |
| `llm_logger.py` | ~25 | Per-run `llm.log` |

## The loop

```
python main.py <url>
      │
      ▼
browser.open_url()          ← one browser, stays open the entire run
show_overlay("thinking")    ← HUD appears immediately on page load
      │
      ▼
discover_workflows()        ← snapshot → LLM identifies N workflows
show_overlay("done", workflows found)
      │
      ├── explore_workflow("search", "/s/") ──────────────────────┐
      │                                                            │
      │   while not done:                                          │
      │     get_page_state()  ← url + title + snapshot parallel   │
      │     MD5 hash check    ← skip if identical to prior step   │
      │     show_overlay("thinking")                               │
      │     reasoner.ask()    ← LLM decides action                │
      │     show_overlay("acting", reasoning, action)             │
      │     _split_actions()  ← split "fill X, click Y" safely    │
      │     browser.run_action() per command                      │
      │     _detect_errors()  ← check post-action snapshot        │
      │     → carry page_error to next step if found              │
      │                                                            │
      ├── explore_workflow("authentication", "/login") ───────────┤
      ├── explore_workflow("hosting", "/host") ───────────────────┘
      │
      ▼
reporter.generate()         ← report.md + graph.json
browser.close()
```

## Termination per workflow (in priority order)

1. **Snapshot hash repeat** — Python checks MD5 of full snapshot against `seen_hashes` set (per workflow). Zero LLM tokens spent.
2. **LLM `done: true`** — model decides all pages in this workflow explored.
3. **LLM returns no action** — nothing left to do.
4. **`_SAFETY_CAP = 50`** — hard guard against infinite loops only.

## Token strategy

- System prompt set **once** via `SystemMessageReplaceConfig` — not repeated each step.
- Each step message: URL + title + snapshot (capped 3000 chars) + optional error context.
- Fresh Copilot session per workflow — no cross-workflow history.
- `get_page_state()` runs url/title/snapshot **concurrently** via `asyncio.to_thread`.

## HUD overlay

Injected into the live browser via `agent-browser eval` at every state change:

| Status | Colour | Shown when |
|---|---|---|
| `thinking` | 🟡 Yellow | Waiting for LLM response |
| `acting` | 🟢 Green | Executing browser action |
| `done` | 🟣 Purple | Discovery complete, workflows listed |

Uses `pointer-events: none` so it never interferes with clicks.

## graph.json structure

Workflow-centric — pages nested inside their workflow, not flat:

```json
{
  "start_url": "...",
  "workflows": [
    {
      "name": "search",
      "pages": [
        {
          "url": "...",
          "screenshot": "screenshots/search_01.png",
          "transitions": [{"to": "...", "action": "click @e18"}]
        }
      ]
    }
  ]
}
```
