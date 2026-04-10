# Bug: PAT rejected by Copilot SDK

**Error:** `checking third-party user token: bad request: Personal Access Tokens are not supported`

**Root cause:** The Copilot SDK endpoint only accepts OAuth tokens (`gho_`, `ghu_`) — not classic GitHub PATs (`ghp_`). The `.env` had a classic PAT set as `GITHUB_TOKEN`.

**Fix:** Use `SubprocessConfig(use_logged_in_user=True)`. The `gh` CLI already holds a valid `gho_` OAuth token from `gh auth login`. The SDK reads it automatically — no `.env` token needed.
