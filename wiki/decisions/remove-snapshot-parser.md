# Decision: Remove snapshot_parser.py

**Context:** An early `snapshot_parser.py` was added to parse the agent-browser accessibility tree text with regex, extract links/buttons/inputs, and produce a ~200-token summary for the LLM.

**Decision:** Deleted. Send the raw `agent-browser snapshot -i` output directly to the LLM.

**Why:**
- `agent-browser snapshot -i` already filters to interactive elements only — it IS the compact representation.
- Our regex parser was a redundant second pass that was less accurate than agent-browser's own accessibility tree processing.
- The `-i` flag already does what we were trying to do manually.
- Fewer moving parts. Less code to maintain.
