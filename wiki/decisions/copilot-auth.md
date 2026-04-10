# Decision: use_logged_in_user over token in .env

**Context:** The Copilot SDK needs a GitHub token. Initial approach was `GITHUB_TOKEN` in `.env`.

**Decision:** Use `SubprocessConfig(use_logged_in_user=True)` and rely on `gh` CLI auth.

**Why:**
- `gh auth login` stores an OAuth `gho_` token in the system keychain — the only token type the Copilot SDK accepts.
- Classic PATs (`ghp_`) are explicitly rejected by the Copilot API endpoint.
- Most developers with Copilot already have `gh` configured — zero extra setup.
- Avoids storing tokens in `.env` files.
