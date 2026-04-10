# Bug: SPA — all workflows blocked by same URL

**Symptom:** On a Single Page Application where all workflows share one URL, every workflow after the first was immediately skipped: `skip — already visited`.

**Root cause:** The dedup check was `url in graph.visited_urls()` — a global check across all workflows. Since the SPA never changes URL, workflow 1 added the URL, and workflows 2 and 3 were blocked before taking a single step.

**Fix:** Removed the URL-based dedup entirely. URL is not a reliable proxy for page state in SPAs. Rely only on snapshot content hash (`_snap_hash`) which detects true duplicates regardless of URL.
