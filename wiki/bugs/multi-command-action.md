# Bug: Multi-command action typed into one field

**Symptom:** The entire string `fill @e3 value P001, fill @e4 value Test Product, fill @e5 value 1, click @e7` was typed into the first form field as literal text.

**Root cause:** The LLM returned multiple commands in one `action` string despite being instructed not to. `browser.run_action()` passed the full string verbatim to `agent-browser`, which interpreted it as a single `fill` value.

**Fix (two layers):**
1. Updated the system prompt: `"ONE agent-browser command only — never chain multiple commands"`.
2. Added `_split_actions()` in `explorer.py` as a safety net — splits on `, ` followed by a known command keyword (`fill|click|type|press|scroll|...`) and executes each command individually.
