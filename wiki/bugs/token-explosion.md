# Bug: 547k tokens — history accumulation

**Symptom:** 547,943 input tokens over ~30 steps for a simple app.

**Root cause:** Two compounding problems:
1. The full `SYSTEM` prompt (~800 tokens) was embedded in every user message — repeated 30 times.
2. The Copilot session maintains conversation history. Each new message includes all prior turns. By step 30, the context had all 30 previous exchanges. Growth is O(n²).

**Fix:**
- Set system prompt once via `SystemMessageReplaceConfig(mode="replace", content=SYSTEM)` passed to `create_session()`. Never repeated in user messages.
- Create a fresh Copilot session per workflow. No cross-workflow history accumulation.
- Cap snapshot at 3000 chars per step.

**Result:** Typical runs now use 15k–40k tokens total.
