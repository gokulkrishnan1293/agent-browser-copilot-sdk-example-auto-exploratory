import asyncio
import sys
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

import browser
import reasoner
import reporter
import llm_logger
from models import AppGraph
from explorer import explore_workflow
from copilot import CopilotClient
from copilot.client import SubprocessConfig
from copilot.session import PermissionHandler

MODEL = "gpt-5-mini"


async def discover_workflows(client: CopilotClient) -> list:
    """Use the already-open browser to identify workflows from current page."""
    url = browser.current_url()
    title = browser.page_title()
    snap = browser.snapshot()
    print(f"[discovery] {title} | {url}")

    session = await client.create_session(
        model=MODEL,
        on_permission_request=PermissionHandler.approve_all,
    )
    try:
        workflows = await reasoner.discover(session, url, snap)
    finally:
        await session.disconnect()

    return workflows


async def run(start_url: str):
    run_dir = f"output/run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    llm_logger.init(run_dir)
    print(f"\n[agent] {start_url}  |  model: {MODEL}  |  run: {run_dir}")

    graph = AppGraph(start_url=start_url)
    token_totals = {"input": 0, "output": 0}

    browser.open_url(start_url)
    browser.show_overlay("Discovery", 0, "thinking", reasoning="Scanning page to identify user workflows…")

    async with CopilotClient(SubprocessConfig(use_logged_in_user=True)) as client:
        workflows = await discover_workflows(client)

        if not workflows:
            print("[discovery] No workflows found — exploring as single flow.")
            workflows = [{"workflow": "main", "entry_url": start_url, "description": "full app"}]

        print(f"\n[discovery] Found {len(workflows)} workflow(s):")
        wf_names = [w["workflow"] for w in workflows]
        for w in workflows:
            print(f"  • {w['workflow']}: {w['entry_url']} — {w.get('description', '')}")

        browser.show_overlay(
            "Discovery", 0, "done",
            reasoning=f"Found {len(workflows)} workflow(s): {', '.join(wf_names)}",
            action="Starting exploration…",
        )
        print()

        for w in workflows:
            entry = w["entry_url"]
            if not entry.startswith("http"):
                entry = start_url.rstrip("/") + "/" + entry.lstrip("/")
            await explore_workflow(
                workflow_name=w["workflow"],
                entry_url=entry,
                client=client,
                graph=graph,
                model=MODEL,
                token_totals=token_totals,
                run_dir=run_dir,
            )

    browser.close()

    print(f"\n[tokens] TOTAL — input: {token_totals['input']:,}  output: {token_totals['output']:,}")
    reporter.generate(graph, out_dir=run_dir)


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <url>")
        sys.exit(1)
    asyncio.run(run(sys.argv[1]))


if __name__ == "__main__":
    main()
