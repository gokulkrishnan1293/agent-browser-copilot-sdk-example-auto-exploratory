# Decision: AppGraph.nodes as list, not dict

**Context:** `nodes` was originally `dict[url, PageNode]`. This broke on SPAs where every workflow shares one URL — later workflows silently overwrote earlier ones.

**Decision:** `nodes: list[PageNode]`. Multiple `PageNode` entries allowed per URL.

**Why:** URL is not a unique identifier for page state — especially on SPAs. The same URL can represent completely different states (empty form, filled form, post-submit). Using URL as key loses that information. A list preserves all observed states.

**visited_urls():** Returns unique URLs via `dict.fromkeys(n.url for n in self.nodes)` — preserves insertion order, deduplicates — used only for LLM context, not for graph structure.
