"""PreInvocation hook: remind Antigravity to persist session findings before /compact."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys


def state_directory() -> Path:
    """Return the runtime directory shared with statusline.py."""
    base = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"
    return Path(base) / "agy-ctx"


def threshold_percent() -> float:
    """Read context guard percentage threshold from environment (default 60)."""
    raw = (
        os.environ.get("AGY_MEMORY_GUARD_PCT")
        or os.environ.get("CLAUDE_MEMORY_GUARD_PCT")
        or "60"
    )
    try:
        return float(raw)
    except ValueError:
        return 60.0


def check_guard(conversation_id: str, state_dir: Path | None = None) -> str | None:
    """Return a one-shot reminder when context usage crosses threshold, else None."""
    if not conversation_id or "/" in conversation_id or ".." in conversation_id:
        return None

    directory = state_dir or state_directory()
    pct_file = directory / f"{conversation_id}.pct"
    marker = directory / f"{conversation_id}.fired"

    try:
        pct = float(pct_file.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None

    threshold = threshold_percent()
    if pct < threshold:
        try:
            marker.unlink()
        except OSError:
            pass
        return None

    if marker.exists():
        return None

    try:
        directory.mkdir(parents=True, exist_ok=True)
        marker.write_text(str(round(pct)), encoding="utf-8")
    except OSError:
        return None

    return (
        f"[context-guard] The context window is at {round(pct)}% "
        f"(threshold {round(threshold)}%). Before continuing long work, persist "
        "this session's state (work completed, decisions taken and open, exact "
        "resume point, and durable lessons) in your task artifact or project "
        "handoff notes, then let the user know it is safe to run /compact. "
        "Do this once; do not repeat it unless reminded again."
    )


def main() -> int:
    """Read PreInvocation payload on stdin and emit strict protojson on stdout."""
    try:
        raw = sys.stdin.read()
        event = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("{}")
        return 0

    cid = event.get("conversationId") if isinstance(event, dict) else ""
    reminder = check_guard(cid if isinstance(cid, str) else "")
    if not reminder:
        print("{}")
        return 0

    payload = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": reminder,
                }
            }
        ],
        "terminationBehavior": "",
    }
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
