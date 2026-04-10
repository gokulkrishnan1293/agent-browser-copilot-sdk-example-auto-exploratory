# agentic-browser Wiki

An AI agent that opens a real browser, maps user workflows, and produces structured reports with screenshots.

---

## Sections

| Folder | What's inside |
|---|---|
| [Setup & Running](setup.md) | Install, auth, run, output structure |
| [Architecture](architecture.md) | File map, the loop, design overview |
| [decisions/](decisions/) | Why we built it this way |
| [bugs/](bugs/) | Bugs hit, root cause, fix applied |
| [ideas/](ideas/) | Unbuilt ideas and future directions |

---

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
gh auth login          # needs gho_ OAuth token, not ghp_ PAT
python main.py https://yourapp.com
```

Output lands in `output/run_YYYYMMDD_HHMMSS/` — never overwrites previous runs.

---

## Decisions log (latest first)

| Decision | File |
|---|---|
| Per-run output directories | [decisions/per-run-output.md](decisions/per-run-output.md) |
| `nodes` as list not dict (SPA fix) | [decisions/nodes-list-not-dict.md](decisions/nodes-list-not-dict.md) |
| Remove snapshot_parser.py | [decisions/remove-snapshot-parser.md](decisions/remove-snapshot-parser.md) |
| Sequential workflows, not parallel | [decisions/sequential-workflows.md](decisions/sequential-workflows.md) |
| SystemMessageReplaceConfig | [decisions/system-message-once.md](decisions/system-message-once.md) |
| use_logged_in_user over PAT | [decisions/copilot-auth.md](decisions/copilot-auth.md) |

## Bugs log (latest first)

| Bug | File |
|---|---|
| Validation errors ignored after submit | [bugs/validation-error-ignored.md](bugs/validation-error-ignored.md) |
| Snapshot dedup false-positive ([:400] hash) | [bugs/snapshot-dedup-false-positive.md](bugs/snapshot-dedup-false-positive.md) |
| SPA: all workflows blocked by same URL | [bugs/spa-url-dedup.md](bugs/spa-url-dedup.md) |
| nodes dict overwrites across workflows | [bugs/nodes-dict-overwrite.md](bugs/nodes-dict-overwrite.md) |
| Multi-command action typed into one field | [bugs/multi-command-action.md](bugs/multi-command-action.md) |
| 547k tokens — history accumulation | [bugs/token-explosion.md](bugs/token-explosion.md) |
| JSON parse error — trailing LLM text | [bugs/json-parse-error.md](bugs/json-parse-error.md) |
| PAT rejected by Copilot SDK | [bugs/pat-rejected.md](bugs/pat-rejected.md) |
