# Bug: JSON parse error — trailing LLM text

**Error:** `Extra data: line 11 column 2 (char 741)`

**Root cause:** The LLM occasionally appends prose after the closing `}` of the JSON response despite instructions. `json.loads()` fails on any trailing text.

**Fix:** Use `json.JSONDecoder().raw_decode(raw[idx:])` where `idx = raw.index("{")`. This parses the first valid JSON object and returns `(obj, end_pos)`, ignoring everything after.
