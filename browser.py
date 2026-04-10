import asyncio
import json
import subprocess
import shlex


def _run(args: str, timeout: int = 30) -> str:
    cmd = ["agent-browser"] + shlex.split(args)
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return (result.stdout + result.stderr).strip()


def _run_raw(args: list[str], timeout: int = 10) -> str:
    """Run with explicit arg list — used when args contain arbitrary text (JS, etc.)."""
    result = subprocess.run(
        ["agent-browser"] + args, capture_output=True, text=True, timeout=timeout
    )
    return (result.stdout + result.stderr).strip()


def open_url(url: str) -> str:
    return _run(f"open {url} --headed", timeout=20)


def snapshot() -> str:
    return _run("snapshot -i", timeout=15)


def run_action(action: str) -> str:
    return _run(action, timeout=20)


def current_url() -> str:
    return _run("get url")


def page_title() -> str:
    return _run("get title")


def screenshot(path: str) -> str:
    return _run(f"screenshot {path}", timeout=10)


async def get_page_state() -> tuple[str, str, str]:
    """Fetch url, title, snapshot concurrently — ~3x faster than sequential."""
    url, title, snap = await asyncio.gather(
        asyncio.to_thread(current_url),
        asyncio.to_thread(page_title),
        asyncio.to_thread(snapshot),
    )
    return url, title, snap


def show_overlay(workflow: str, step: int, status: str, reasoning: str = "", action: str = ""):
    """Inject a floating HUD into the live browser showing agent thought process."""
    data = json.dumps({
        "workflow": workflow, "step": step,
        "status": status, "reasoning": reasoning, "action": action,
    })
    js = f"""(function(){{
  var d={data};
  var o=document.getElementById('__agent_hud');
  if(!o){{
    o=document.createElement('div');o.id='__agent_hud';
    o.style='position:fixed;top:12px;right:12px;z-index:2147483647;background:rgba(0,0,0,0.88);color:#e0e0e0;font-family:monospace;font-size:11px;line-height:1.5;padding:14px 16px;border-radius:10px;max-width:360px;border:1px solid #444;box-shadow:0 4px 24px rgba(0,0,0,0.5);word-break:break-word;pointer-events:none';
    document.body.appendChild(o);
  }}
  var statusColor = d.status==='thinking' ? '#facc15' : d.status==='acting' ? '#4ade80' : d.status==='done' ? '#a78bfa' : '#60a5fa';
  o.innerHTML='<div style="color:#fff;font-weight:bold;margin-bottom:6px">🤖 '+d.workflow+' &nbsp;<span style="font-size:10px;color:#888">step '+d.step+'</span></div>'
    +'<div style="color:'+statusColor+';margin-bottom:6px;font-size:10px;text-transform:uppercase;letter-spacing:1px">⬤ '+d.status+'</div>'
    +(d.reasoning?'<div style="color:#ccc;margin-bottom:6px">'+d.reasoning+'</div>':'')
    +(d.action?'<div style="color:#4ade80;margin-top:4px">→ '+d.action+'</div>':'');
}})()"""
    _run_raw(["eval", js])


def close() -> str:
    return _run("close --all")
