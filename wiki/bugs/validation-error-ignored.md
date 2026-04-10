# Bug: Validation errors ignored — agent moves on after failed submit

**Symptom:** Form submit failed with browser validation error ("Please enter a valid value. The two nearest valid values are 2 and 3.") but the agent proceeded to the next workflow as if nothing happened.

**Root cause:** Two issues:
1. The LLM filled a decimal value (`2.5`) into a field with `step="1"` (integers only).
2. After the failed submit, the agent took a new snapshot — but since the form was still visible with same structure, the hash matched a prior step → dedup fired → workflow ended.

**Fix:**
1. After every action batch, Python scans the post-action snapshot for error patterns (`alert`, `aria-invalid`, `validationMessage`, `invalid value`, etc.) using `_detect_errors()`.
2. If errors are found, they are stored in `page_error` and injected into the next LLM prompt: `⚠️ Page validation error after last action: ... You must handle this error — use a valid value or a different action.`
3. The LLM then corrects its approach (e.g. use `2` instead of `2.5`) rather than skipping.
