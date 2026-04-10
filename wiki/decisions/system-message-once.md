# Decision: SystemMessageReplaceConfig — set system prompt once

**Context:** Early implementation embedded the full `SYSTEM` prompt (~800 tokens) in every user message. Combined with session history accumulation, this caused 547k tokens over 30 steps.

**Decision:** Pass system prompt via `SystemMessageReplaceConfig(mode="replace", content=SYSTEM)` to `create_session()`. Each step message contains only URL + title + snapshot + optional error context.

**Why `mode="replace"`:** The `replace` mode removes the SDK's default instructions entirely and uses only ours. `append` mode would combine both, wasting tokens on SDK boilerplate we don't need.

**Trade-off:** `replace` removes SDK safety guardrails. Acceptable here since we control all inputs and outputs.
