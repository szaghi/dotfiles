"""SessionStart hook: inject shared Claude instructions and path-gated topic files."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

MAX_PROJECT_BYTES = 24_000


def _resolve(raw: str | Path) -> Path:
    try:
        return Path(raw).expanduser().resolve()
    except OSError:
        return Path(raw).expanduser()


def _read_utf8(path: Path, limit: int | None = None) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if limit is not None and len(text.encode("utf-8")) > limit:
        lines = text.splitlines(keepends=True)
        kept: list[str] = []
        used = 0
        for line in lines:
            size = len(line.encode("utf-8"))
            if used + size > limit:
                break
            kept.append(line)
            used += size
        text = (
            "".join(kept)
            + "\n[... truncated at 24 KB; read CLAUDE.md for full file ...]\n"
        )
    return text.strip()


def _roots_from_event(event: dict[str, Any]) -> list[Path]:
    roots: list[Path] = []
    seen: set[Path] = set()
    candidates: list[str] = []
    cwd = event.get("cwd")
    if isinstance(cwd, str) and cwd:
        candidates.append(cwd)
    workspaces = event.get("workspacePaths")
    if isinstance(workspaces, list):
        for item in workspaces:
            if isinstance(item, str) and item:
                candidates.append(item)
    if not candidates:
        candidates.append(str(Path.cwd()))
    for raw in candidates:
        resolved = _resolve(raw)
        if resolved not in seen:
            seen.add(resolved)
            roots.append(resolved)
    return roots


def _is_under(path: Path, parent: Path) -> bool:
    return path == parent or parent in path.parents


def build_context(event: dict[str, Any], home: Path | None = None) -> str:
    """Assemble startup context from ~/.claude and any CLAUDE.md-only workspace."""
    home_real = _resolve(home or Path.home())
    claude_dir = home_real / ".claude"
    roots = _roots_from_event(event)
    sections: list[str] = []

    global_claude = _read_utf8(claude_dir / "CLAUDE.md")
    if global_claude:
        sections.append(f"# Context loaded from ~/.claude/CLAUDE.md\n\n{global_claude}")

    fortran_root = home_real / "fortran"
    if any(_is_under(root, fortran_root) for root in roots):
        for topic in ("CLAUDE-fortran.md", "CLAUDE-gpu.md"):
            content = _read_utf8(claude_dir / topic)
            if content:
                sections.append(f"# Context loaded from ~/.claude/{topic}\n\n{content}")

    for root in roots:
        if not root.is_dir():
            continue
        if (root / "AGENTS.md").is_file() or (root / "GEMINI.md").is_file():
            continue
        project_claude = root / "CLAUDE.md"
        if project_claude.is_file():
            content = _read_utf8(project_claude, limit=MAX_PROJECT_BYTES)
            if content:
                sections.append(
                    f"# Project context loaded from {project_claude}\n\n{content}"
                )

    return "\n\n".join(sections)


def main() -> int:
    """Read SessionStart payload on stdin and emit strict protojson on stdout."""
    try:
        raw = sys.stdin.read()
        event = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        event = {}

    if not isinstance(event, dict):
        event = {}

    context = build_context(event)
    if not context:
        print("{}")
        return 0

    payload = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": context,
                }
            }
        ]
    }
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
