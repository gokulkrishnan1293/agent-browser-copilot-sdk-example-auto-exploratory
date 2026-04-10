# Bug: nodes dict overwrites across workflows — last workflow wins

**Symptom:** `graph.json` and `report.md` only contained the last workflow's pages. All prior workflows were missing.

**Root cause:** `AppGraph.nodes` was a `dict` keyed by URL. On a SPA all workflows visit the same URL, so each `add_page()` call overwrote the previous workflow's `PageNode`. After 3 workflows, only 1 entry remained.

**Fix:** Changed `nodes` from `dict` (url → PageNode) to `list[PageNode]`. Multiple workflows can now record independent `PageNode` entries for the same URL. `visited_urls()` returns unique URLs using `dict.fromkeys()` to preserve order.
