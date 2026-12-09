"""Solarized dark research status line for the Antigravity CLI (agy)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

RESET = "\033[0m"
ORANGE = "\033[38;5;166m"
YELLOW = "\033[38;5;136m"
BLUE = "\033[38;5;33m"
WHITE = "\033[38;5;15m"
DIM = "\033[38;5;240m"
GREEN = "\033[38;5;64m"
VIOLET = "\033[38;5;61m"
RED = "\033[38;5;124m"
SEP = f"{DIM} │ {RESET}"


def pct_color(percent: float) -> str:
    """Return the Solarized 256-colour escape for a usage percentage."""
    if percent >= 95:
        return RED
    if percent >= 80:
        return ORANGE
    if percent >= 50:
        return YELLOW
    return GREEN


def battery(percent: float) -> str:
    """Render a fixed-width eight-cell battery bar."""
    cells = 8
    filled = int(min(100.0, max(0.0, percent)) * cells / 100.0 + 0.5)
    return "[" + "█" * filled + "░" * (cells - filled) + "]"


def sanitize(value: str) -> str:
    """Replace non-printable characters from filesystem paths or branch names."""
    return "".join(ch if ch.isprintable() else "?" for ch in value)


def format_path(cwd: str) -> str:
    """Shorten a working directory relative to the user's home directory."""
    path = Path(cwd)
    home = Path.home()
    if path.is_relative_to(home):
        rel = path.relative_to(home)
        return "~" if str(rel) == "." else f"~/{rel}"
    return cwd


def git_summary(cwd: str, fallback_branch: str = "") -> str:
    """Inspect git status with a short deadline and format branch state."""
    try:
        status = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-c",
                "core.fsmonitor=false",
                "status",
                "--porcelain=v2",
                "--branch",
                "--show-stash",
                "--ignore-submodules=all",
                "-z",
            ],
            cwd=cwd,
            capture_output=True,
            timeout=0.4,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError, ValueError):
        return sanitize(fallback_branch) if fallback_branch else ""

    branch = oid = tracking = ""
    staged = modified = untracked = stash = False
    records = iter(status.split(b"\0"))
    for entry in records:
        if entry.startswith(b"# branch.head "):
            branch = os.fsdecode(entry[14:])
        elif entry.startswith(b"# branch.oid "):
            oid = entry[13:21].decode("ascii", "replace")
        elif entry.startswith(b"# branch.ab "):
            ahead, behind = entry[12:].decode("ascii", "replace").split()
            tracking = ("↑" + ahead[1:] if ahead != "+0" else "") + (
                "↓" + behind[1:] if behind != "-0" else ""
            )
        elif entry.startswith(b"# stash "):
            stash = True
        elif entry.startswith(b"? "):
            untracked = True
        elif entry.startswith((b"1 ", b"2 ", b"u ")):
            staged |= entry[2:3] != b"."
            modified |= entry[3:4] != b"."
            if entry.startswith(b"2 "):
                next(records, None)

    if branch == "(detached)":
        branch = oid
    marks = "".join(
        mark
        for mark, active in (
            ("+", staged),
            ("!", modified),
            ("?", untracked),
            ("$", stash),
        )
        if active
    )
    if not branch:
        return ""
    suffix = f"{ORANGE}{marks}{tracking}" if (marks or tracking) else ""
    return f"{YELLOW}{sanitize(branch)}{suffix}{RESET}"


def write_context_sidecar(session_id: str, used_pct: float | None) -> None:
    """Persist context usage for hooks/context_memory_guard.py."""
    if not session_id or used_pct is None or "/" in session_id or ".." in session_id:
        return
    base = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"
    directory = Path(base) / "agy-ctx"
    try:
        directory.mkdir(parents=True, exist_ok=True)
        (directory / f"{session_id}.pct").write_text(
            f"{used_pct:.2f}", encoding="utf-8"
        )
    except OSError:
        pass


def render(state: dict[str, Any]) -> str:
    """Format the Antigravity CLI JSON payload as a Solarized status line."""
    parts: list[str] = []

    tier = state.get("plan_tier")
    if isinstance(tier, str) and tier:
        parts.append(f"{GREEN}{sanitize(tier)}{RESET}")

    model = state.get("model") if isinstance(state.get("model"), dict) else {}
    model_name = model.get("display_name") or model.get("id") or ""
    effort = model.get("effort")
    if isinstance(model_name, str) and model_name:
        label = sanitize(model_name)
        if (
            isinstance(effort, str)
            and effort
            and f"({effort.lower()})" not in label.lower()
        ):
            label = f"{label}{DIM}·{sanitize(effort)}{RESET}"
            parts.append(
                f"{VIOLET}{sanitize(model_name)}{RESET}{DIM}·{sanitize(effort)}{RESET}"
            )
        else:
            parts.append(f"{VIOLET}{label}{RESET}")

    workspace = (
        state.get("workspace") if isinstance(state.get("workspace"), dict) else {}
    )
    cwd = workspace.get("current_dir") or state.get("cwd") or ""
    vcs = state.get("vcs") if isinstance(state.get("vcs"), dict) else {}
    fallback_branch = vcs.get("branch") if vcs.get("type") == "git" else ""
    if isinstance(cwd, str) and cwd:
        parts.append(f"{BLUE}{sanitize(format_path(cwd))}{RESET}")
        git_part = git_summary(
            cwd,
            fallback_branch if isinstance(fallback_branch, str) else "",
        )
        if git_part:
            parts.append(git_part)

    ctx = (
        state.get("context_window")
        if isinstance(state.get("context_window"), dict)
        else {}
    )
    window = ctx.get("context_window_size")
    current_usage = (
        ctx.get("current_usage") if isinstance(ctx.get("current_usage"), dict) else {}
    )
    used_pct_raw = ctx.get("used_percentage")
    used_pct: float | None = (
        float(used_pct_raw) if isinstance(used_pct_raw, int | float) else None
    )

    sid = state.get("session_id") or state.get("conversation_id") or ""
    if isinstance(sid, str):
        write_context_sidecar(sid, used_pct)

    if used_pct is not None:
        color = pct_color(used_pct)
        parts.append(f"{WHITE}ctx {color}{battery(used_pct)} {round(used_pct)}%{RESET}")

    if isinstance(window, int) and window > 0:
        cur_in = current_usage.get("input_tokens")
        cur_out = current_usage.get("output_tokens") or 0
        if isinstance(cur_in, int) and isinstance(cur_out, int):
            remaining = max(0, window - (cur_in + cur_out))
        elif used_pct is not None:
            remaining = max(0, round(window * (100.0 - used_pct) / 100.0))
        else:
            remaining = None
        if remaining is not None:
            parts.append(f"{DIM}left{RESET} {WHITE}{remaining:,} tok{RESET}")

    tot_in = ctx.get("total_input_tokens")
    tot_out = ctx.get("total_output_tokens")
    if isinstance(tot_in, int) and isinstance(tot_out, int) and (tot_in or tot_out):
        parts.append(
            f"{DIM}in{RESET} {WHITE}{tot_in:,}{RESET} "
            f"{DIM}out{RESET} {WHITE}{tot_out:,}{RESET} "
            f"{DIM}Σ{RESET} {WHITE}{tot_in + tot_out:,}{RESET}"
        )

    return SEP.join(parts)


def main() -> int:
    """Read statusLine JSON from stdin and write ANSI-formatted line to stdout."""
    try:
        raw = sys.stdin.read()
        state = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return 0
    if not isinstance(state, dict):
        return 0
    line = render(state)
    if line:
        sys.stdout.write(line)
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
