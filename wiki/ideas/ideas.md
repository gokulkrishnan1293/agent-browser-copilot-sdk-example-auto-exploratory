# Ideas & Future Directions

Unbuilt. Rough notes.

---

## Vision-based reasoning

Currently uses accessibility tree text. Could pass screenshots to a vision-capable model (`claude-sonnet-4.6` supports images) for pages where the DOM doesn't reflect visual state well (canvas, iframes, custom renderers).

```python
# rough idea
attachments=[{"type": "file", "path": shot}]
await session.send_and_wait(prompt, attachments=attachments)
```

---

## Network request interception

`agent-browser network requests` captures all XHR/fetch calls. Could map the API layer alongside the UI layer — producing both a UI flow graph and an API call graph per workflow.

Useful for: understanding what backend calls each user action triggers.

---

## Mermaid / D3 graph export

`graph.json` has all the data. A reporter variant that outputs a Mermaid flowchart:

```
flowchart LR
  home --> search_results
  search_results --> listing_detail
  listing_detail --> checkout
```

Or D3 force graph for interactive exploration in the browser.

---

## Run diff — compare two graph.json files

`python diff.py output/run_A/graph.json output/run_B/graph.json`

Shows: new workflows discovered, removed pages, changed observations, new transitions. Useful for tracking how an app changes across versions.

---

## Watch mode

```bash
python main.py https://localhost:3000 --watch
```

Re-runs exploration automatically when source files change (via `watchfiles`). Keeps the report fresh during development.

---

## Confidence scoring

Ask the LLM to score its own confidence per page: "how confident are you that you've fully explored this workflow?". Stop early on high confidence, flag low confidence pages for manual review.

---

## Multi-tab workflows

Some apps open links in new tabs (OAuth redirects, payment pages). Currently agent-browser tracks one tab. Could use `agent-browser tab list` + `agent-browser tab activate` to follow multi-tab flows.

---

## Authenticated crawl depth control

Currently auth is all-or-nothing (you fill credentials, agent continues). Could allow specifying which workflows should attempt auth and which should explore the unauthenticated version — producing both views in one run.
