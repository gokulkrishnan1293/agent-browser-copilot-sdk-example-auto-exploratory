"""Single-workflow explorer. Reuses the already-open browser — just navigates to entry URL."""
import re
import hashlib
from pathlib import Path
import browser
import reasoner
import llm_logger
from models import AppGraph, PageNode, FlowEdge
from copilot import CopilotClient
from copilot.session import PermissionHandler

_SAFETY_CAP = 50
_CMD_RE = re.compile(
    r',\s*(?=fill|click|type|press|scroll|open|check|uncheck|select|hover|focus|wait|keyboard)'
)
_ERROR_PATTERNS = re.compile(
    r'alert|role=alert|aria-invalid|validationMessage|error|invalid value|please enter a valid',
    re.IGNORECASE
)


def _split_actions(action: str) -> list[str]:
    return [p.strip() for p in _CMD_RE.split(action) if p.strip()]


def _snap_hash(snap: str) -> str:
    """Full-content hash — not just first 400 chars."""
    return hashlib.md5(snap.encode()).hexdigest()


def _detect_errors(snap: str) -> str:
    """Extract validation/alert messages from snapshot to feed back to LLM."""
    errors = []
    for line in snap.splitlines():
        if _ERROR_PATTERNS.search(line):
            errors.append(line.strip())
    return "\n".join(errors[:5]) if errors else ""


def _print_tokens(usage: dict, totals: dict):
    inp, out, ms = usage.get("input", 0), usage.get("output", 0), usage.get("duration_ms", 0)
    totals["input"] += inp
    totals["output"] += out
    print(f"  [tokens] in={inp:,} out={out:,} {ms}ms | total in={totals['input']:,} out={totals['output']:,}")


def _take_screenshot(workflow: str, step: int, run_dir: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", workflow.lower()).strip("_")
    Path(f"{run_dir}/screenshots").mkdir(parents=True, exist_ok=True)
    rel = f"screenshots/{slug}_{step:02d}.png"
    browser.screenshot(f"{run_dir}/{rel}")
    return rel


async def explore_workflow(
    workflow_name: str,
    entry_url: str,
    client: CopilotClient,
    graph: AppGraph,
    model: str,
    token_totals: dict,
    run_dir: str = "output",
):
    print(f"\n{'═'*60}")
    print(f"[{workflow_name}] Navigating → {entry_url}")
    browser.open_url(entry_url)

    session = await client.create_session(
        model=model,
        system_message=reasoner.system_message_config(),
        on_permission_request=PermissionHandler.approve_all,
    )

    auth_done = False
    seen_hashes: set[str] = set()   # full-content hashes, per workflow only
    page_error: str = ""            # validation/alert text carried to next step
    step = 0

    try:
        while step < _SAFETY_CAP:
            step += 1
            url, title, snap = await browser.get_page_state()

            h = _snap_hash(snap)
            if h in seen_hashes:
                print(f"  [{workflow_name}] skip — identical snapshot (hash match), workflow exhausted")
                llm_logger.log_event(f"[{workflow_name}] Repeated snapshot at step {step}")
                break
            seen_hashes.add(h)

            shot = _take_screenshot(workflow_name, step, run_dir)
            print(f"\n  [{workflow_name}] step {step:02d} | {url}")
            print(f"  [title]      {title}")
            print(f"  [screenshot] {shot}")
            if page_error:
                print(f"  [page error] {page_error}")

            browser.show_overlay(workflow_name, step, "thinking", reasoning="Analysing page…")

            try:
                decision, usage = await reasoner.ask(
                    session, url, title, snap,
                    graph.visited_urls(), workflow_hint=workflow_name,
                    page_error=page_error,
                )
            except Exception as e:
                print(f"  [error] {e}")
                break

            page_error = ""   # reset after passing to LLM
            _print_tokens(usage, token_totals)
            wf_label = decision.get("workflow", workflow_name)
            reasoning = decision.get("reasoning", "")
            action = decision.get("action", "")
            print(f"  [workflow] {wf_label} — {decision.get('workflow_step', '')}")
            print(f"  [action]   {action}  |  {reasoning}")
            browser.show_overlay(workflow_name, step, "acting", reasoning=reasoning, action=action)

            if decision.get("needs_auth") and not auth_done:
                auth_done = True
                llm_logger.log_event(f"[{workflow_name}] Auth pause at {url}")
                print(f"\n  [auth] Fill credentials in the browser, then press Enter...")
                input("  → Press Enter when done: ")
                continue

            graph.add_page(PageNode(
                url=url, title=title,
                page_type=decision.get("page_type", "unknown"),
                observation=decision.get("observation", ""),
                key_elements=decision.get("key_elements", []),
                workflow=decision.get("workflow", workflow_name),
                screenshot=shot,
            ))

            if decision.get("done"):
                print(f"  [{workflow_name}] Workflow complete ({step} steps).")
                break

            action = decision.get("action", "").strip()
            if not action:
                print(f"  [{workflow_name}] No action returned — workflow exhausted.")
                break

            prev_url = url
            for cmd in _split_actions(action):
                browser.show_overlay(workflow_name, step, "acting", reasoning=reasoning, action=cmd)
                print(f"  [cmd] {cmd}")
                result = browser.run_action(cmd)
                if result:
                    print(f"  [browser] {result[:100]}")

            # Detect validation errors / alerts after actions complete
            _, _, post_snap = await browser.get_page_state()
            page_error = _detect_errors(post_snap)

            new_url = browser.current_url()
            if new_url and new_url != prev_url:
                graph.add_edge(FlowEdge(
                    from_url=prev_url, to_url=new_url,
                    action=action, reasoning=decision.get("reasoning", ""),
                    workflow=decision.get("workflow", workflow_name),
                ))
    finally:
        await session.disconnect()
