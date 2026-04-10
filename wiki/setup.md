# Setup & Running

## Prerequisites

- Node.js (for agent-browser)
- Python 3.11+
- GitHub account with Copilot subscription
- `gh` CLI authenticated

## Install

```bash
# 1. agent-browser (global, already done if you see it in PATH)
npm install -g agent-browser
agent-browser install          # downloads Chrome for Testing

# 2. Python environment
cd agentic-browser
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Auth

The Copilot SDK requires an OAuth token (`gho_`). Classic PATs (`ghp_`) are rejected. Use the `gh` CLI which already holds the right token.

```bash
gh auth status   # should show gho_*** under Token
# if not:
gh auth login
```

The SDK picks this up automatically via `SubprocessConfig(use_logged_in_user=True)`. No `.env` config needed.

## Run

```bash
python main.py <url>

# Examples
python main.py https://yourapp.com
python main.py https://github.com
python main.py https://airbnb.co.in
```

## Output per run

Each run creates its own timestamped directory — nothing is ever overwritten.

```
output/
└── run_20260410_164832/
    ├── report.md          ← human guide, workflows → pages → screenshots
    ├── graph.json         ← workflow-centric, pages + transitions nested inside
    ├── llm.log            ← every prompt sent + response received + token counts
    └── screenshots/
        ├── search_01.png
        ├── search_02.png
        └── authentication_01.png
```

## Changing the model

Edit `MODEL` in `main.py` (line 17):

```python
MODEL = "gpt-5-mini"        # free, fast — default
MODEL = "claude-sonnet-4.6" # smarter, vision support
MODEL = "claude-opus-4.6"   # most capable, 3x cost
```

## Login flows

When the agent hits a login page it prints:

```
[auth] Fill credentials in the browser, then press Enter...
  → Press Enter when done:
```

Type directly in the browser window. Submit. Handle 2FA. Press Enter — the agent continues from whatever state the browser is now in.
