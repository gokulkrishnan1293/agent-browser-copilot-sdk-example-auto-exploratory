import json
from copilot import CopilotSession
from copilot.session import SystemMessageReplaceConfig, PermissionHandler
from copilot.generated.session_events import SessionEventType
import llm_logger

SYSTEM = """You are a web app flow explorer. You receive agent-browser accessibility snapshots and decide the next exploration action.

Respond ONLY with a valid JSON object:
{
  "observation": "what this page does",
  "page_type": "home|login|dashboard|form|listing|detail|settings|modal|other",
  "workflow": "current workflow name (e.g. authentication, search, booking, hosting, profile)",
  "workflow_step": "step description (e.g. step 2 of 3: submit login form)",
  "action": "ONE agent-browser command only — never chain multiple commands (e.g. fill @e3 Test OR click @e5 — not both)",
  "reasoning": "why this advances the workflow exploration",
  "needs_auth": false,
  "done": false
}

Rules: complete one workflow before starting another. Set done=true only when ALL workflows are explored. Never revisit visited URLs."""

DISCOVER_PROMPT = """From this page snapshot, identify all distinct user workflows in the app.
Reply ONLY with a JSON array (max 5):
[{"workflow": "name", "entry_url": "relative or full url", "description": "what the user does"}]"""


def system_message_config():
    return SystemMessageReplaceConfig(mode="replace", content=SYSTEM)


async def discover(session: CopilotSession, url: str, snap: str) -> list:
    prompt = f"URL: {url}\n\n{DISCOVER_PROMPT}\n\nSnapshot:\n{snap[:3000]}"
    llm_logger.log_request("discover", prompt)
    event = await session.send_and_wait(prompt, timeout=60.0)
    if event is None:
        return []
    raw = event.data.content.strip()
    llm_logger.log_response("discover", raw, {})
    try:
        idx = raw.index("[")
        result, _ = json.JSONDecoder().raw_decode(raw[idx:])
        return result
    except Exception:
        return []


async def ask(session: CopilotSession, url: str, title: str, snap: str,
              visited: list, workflow_hint: str = "",
              page_error: str = "") -> tuple[dict, dict]:
    visited_str = ", ".join(visited[-6:]) if visited else "none"
    hint = f"Current workflow: {workflow_hint}\n" if workflow_hint else ""
    error_note = f"\n⚠️ Page validation error after last action: {page_error}\nYou must handle this error — use a valid value or a different action.\n" if page_error else ""
    prompt = f"{hint}Visited: {visited_str}\nURL: {url}\nTitle: {title}{error_note}\n\nSnapshot:\n{snap[:3000]}"

    usage: dict = {}

    def _capture(event):
        if event.type == SessionEventType.ASSISTANT_USAGE:
            d = event.data
            usage["input"] = int(getattr(d, "input_tokens", 0) or 0)
            usage["output"] = int(getattr(d, "output_tokens", 0) or 0)
            usage["duration_ms"] = int(getattr(d, "duration", 0) or 0)

    llm_logger.log_request(f"ask wf={workflow_hint}", prompt)
    unsub = session.on(_capture)
    try:
        event = await session.send_and_wait(prompt, timeout=90.0)
    finally:
        unsub()

    if event is None:
        raise RuntimeError("No response from Copilot")

    raw = event.data.content.strip()
    llm_logger.log_response(f"ask wf={workflow_hint}", raw, usage)
    idx = raw.index("{")
    result, _ = json.JSONDecoder().raw_decode(raw[idx:])
    return result, usage
