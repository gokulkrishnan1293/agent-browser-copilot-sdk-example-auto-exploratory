import json
from pathlib import Path
from models import AppGraph


def _build_workflow_graph(graph: AppGraph) -> list:
    """Build workflow-centric structure: each workflow contains its pages + transitions."""
    wf_map: dict = {}

    for node in graph.nodes:
        wf = node.workflow or "unknown"
        if wf not in wf_map:
            wf_map[wf] = {"name": wf, "pages": []}

        page_transitions = [
            {"to": e.to_url, "action": e.action, "reasoning": e.reasoning}
            for e in graph.edges
            if e.from_url == node.url and e.workflow == wf
        ]
        wf_map[wf]["pages"].append({
            "url": node.url,
            "title": node.title,
            "page_type": node.page_type,
            "observation": node.observation,
            "key_elements": node.key_elements,
            "screenshot": node.screenshot,
            "transitions": page_transitions,
        })

    return list(wf_map.values())


def _write_json(graph: AppGraph, path: Path):
    data = {
        "start_url": graph.start_url,
        "total_pages": len(graph.nodes),
        "total_transitions": len(graph.edges),
        "workflows": _build_workflow_graph(graph),
    }
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _write_markdown(graph: AppGraph, path: Path):
    workflows = _build_workflow_graph(graph)
    lines = [
        "# App Exploration Report\n",
        f"**Start URL:** {graph.start_url}  ",
        f"**Pages:** {len(graph.nodes)}  ",
        f"**Workflows:** {len(workflows)}  \n",
        "---\n",
    ]

    for wf in workflows:
        lines.append(f"## {wf['name'].replace('_', ' ').title()}\n")
        for page in wf["pages"]:
            lines.append(f"### {page['title'] or page['url']}")
            lines.append(f"**URL:** `{page['url']}`  ")
            lines.append(f"**Type:** `{page['page_type']}`  ")
            lines.append(f"**Observation:** {page['observation']}  ")
            if page["key_elements"]:
                lines.append("**Key Elements:** " + ", ".join(page["key_elements"]))
            if page["screenshot"]:
                lines.append(f"\n![{page['title']}]({page['screenshot']})\n")
            if page["transitions"]:
                lines.append("**Transitions:**")
                for t in page["transitions"]:
                    lines.append(f"- `{t['action']}` → `{t['to']}`  \n  _{t['reasoning']}_")
            lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def generate(graph: AppGraph, out_dir: str = "output"):
    Path(out_dir).mkdir(exist_ok=True)
    _write_markdown(graph, Path(out_dir) / "report.md")
    _write_json(graph, Path(out_dir) / "graph.json")
    print(f"\n[reporter] Saved → {out_dir}/report.md  and  {out_dir}/graph.json")
