# Bug: Snapshot dedup false-positive — workflow stops too early

**Symptom:** `skip — identical content seen before, workflow exhausted` fired after clicking Edit on a form, even though the page content had changed.

**Root cause:** Dedup signature was `snap[:400]` — the first 400 characters of the accessibility tree. On most pages the top of the tree is navigation/title which never changes. The form fields with different values appeared further down. Two different page states produced identical 400-char prefixes → false duplicate.

**Fix:** Replace `snap[:400]` with `hashlib.md5(snap.encode()).hexdigest()`. The full snapshot is hashed, so only truly identical page states match. Changed `seen_snaps: list` to `seen_hashes: set` for O(1) lookup.
