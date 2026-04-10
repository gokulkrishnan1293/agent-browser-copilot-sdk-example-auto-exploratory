"""Logs every LLM exchange (prompt + response + tokens) to <run_dir>/llm.log."""
import logging
from pathlib import Path

_logger = logging.getLogger("llm")
_logger.setLevel(logging.DEBUG)
_logger.propagate = False
_SEP = "─" * 80


def init(run_dir: str):
    """Call once at startup with the run directory. Clears any previous handlers."""
    for h in _logger.handlers[:]:
        _logger.removeHandler(h)
    Path(run_dir).mkdir(parents=True, exist_ok=True)
    fh = logging.FileHandler(f"{run_dir}/llm.log", encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(message)s"))
    _logger.addHandler(fh)


def log_request(step: str, prompt: str):
    _logger.debug(f"\n{_SEP}\n>>> REQUEST  [{step}]\n{_SEP}\n{prompt}\n")


def log_response(step: str, raw: str, usage: dict):
    inp, out, ms = usage.get("input", "?"), usage.get("output", "?"), usage.get("duration_ms", "?")
    _logger.debug(f"\n<<< RESPONSE [{step}]  in={inp} out={out} tokens  {ms}ms\n{_SEP}\n{raw}\n")


def log_event(msg: str):
    _logger.debug(f"\n[EVENT] {msg}")
