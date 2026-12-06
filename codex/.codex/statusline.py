"""Research footer for the Codex TUI's stdio MCP statusline protocol."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import Any

URI = "ui://research-status/footer"
TOOL = {
    "name": "statusline",
    "title": "Research status",
    "description": "Render the Codex research footer.",
    "inputSchema": {"type": "object", "properties": {}},
    "_meta": {
        "openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}
    },
}


def login_email() -> str:
    """Read only the display claim from this Codex home's file-based login."""
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        auth = json.loads((home / "auth.json").read_bytes())
        if auth.get("auth_mode") not in (None, "chatgpt", "chatgptAuthTokens"):
            return ""
        payload = auth["tokens"]["id_token"].split(".")[1]
        claims = json.loads(
            base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        )
        email = claims.get("email")
        if isinstance(email, str) and email.isprintable():
            return email
    except (OSError, ValueError, KeyError, IndexError, AttributeError, TypeError):
        pass
    return ""


@lru_cache(maxsize=8)
def git_summary(cwd: str, interval: int) -> str:
    """Refresh Git once per directory per short interval, within the TUI read deadline."""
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
        return ""
    branch = oid = tracking = ""
    staged = modified = untracked = stash = False
    # In -z mode a rename/copy record has a second, unprefixed filename.
    records = iter(status.split(b"\0"))
    for entry in records:
        if entry.startswith(b"# branch.head "):
            branch = os.fsdecode(entry[14:])
        elif entry.startswith(b"# branch.oid "):
            oid = entry[13:21].decode("ascii", "replace")
        elif entry.startswith(b"# branch.ab "):
            ahead, behind = entry[12:].decode().split()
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
        for mark, on in (("+", staged), ("!", modified), ("?", untracked), ("$", stash))
        if on
    )
    return branch + marks + tracking


def battery(percent: float) -> str:
    """Render a fixed-width battery with eight cells."""
    cells = 8
    filled = int(min(100, max(0, percent)) * cells / 100 + 0.5)
    return "[" + "█" * filled + "░" * (cells - filled) + "]"


def five_hour_remaining(account: dict[str, Any]) -> float | None:
    """Read the remaining percentage of the main Codex five-hour allowance."""
    for snapshot in account.get("rate_limits", []):
        if snapshot.get("limit_id") != "codex":
            continue
        for key in ("primary_limit", "secondary_limit"):
            window = snapshot.get(key)
            if window and window.get("window_minutes") == 300:
                return min(100, max(0, 100 - window["used_percent"]))
    return None


def render(state: dict[str, Any]) -> dict[str, Any] | None:
    thread = state.get("thread")
    if not thread:
        return None
    model = thread.get("model", {})
    cwd = thread.get("workspace", {}).get("cwd", "")
    usage = thread.get("usage", {})
    context = usage.get("context", {})
    fields = []

    def add(value: str, color: str) -> None:
        if value:
            # Paths and branch names come from the filesystem.
            safe = "".join(c if c.isprintable() else "?" for c in value)
            fields.append(
                {"type": "text", "props": {"color": color}, "children": [safe]}
            )

    if model.get("provider") == "openai":
        add(login_email(), "status-metadata")
    add(model.get("display_name") or model.get("id") or "", "status-model")
    if cwd:
        path = Path(cwd)
        home = Path.home()
        add(
            str(Path("~") / path.relative_to(home))
            if path.is_relative_to(home)
            else cwd,
            "status-path",
        )
        add(git_summary(cwd, int(time.monotonic() // 3)), "status-branch")
    window = context.get("context_window_size")
    used = context.get("used_tokens")
    percent = context.get("used_percentage")
    remaining_field = ""
    if window is not None and window > 0 and used is not None:
        remaining = max(0, window - used)
        remaining_percent = 100 * remaining / window
        remaining_field = f"ctx left {battery(remaining_percent)} {remaining:,} tok"
        if percent is None:
            percent = 100 - remaining_percent
    if percent is not None:
        add(f"ctx {battery(percent)} {percent:g}%", "status-usage")
    add(remaining_field, "status-usage")
    if (quota := five_hour_remaining(state.get("account", {}))) is not None:
        add(f"5h left {battery(quota)} {quota:g}%", "status-limit")
    if (total := usage.get("total")) is not None:
        incoming, outgoing = total["total_input_tokens"], total["output_tokens"]
        add(f"in {incoming:,}", "status-usage")
        add(f"out {outgoing:,}", "status-usage")
        add(f"Σ {incoming + outgoing:,}", "status-usage")
    return {"type": "row", "props": {"gap": 2, "wrap": "wrap"}, "children": fields}


def respond(method: str, params: dict[str, Any]) -> dict[str, Any]:
    resource = {"uri": URI, "mimeType": "application/json"}
    if method == "initialize":
        return {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "research-status", "version": "1.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == TOOL["name"]:
        return {
            "content": [
                {
                    "type": "text",
                    "text": "Research status is displayed in the terminal footer.",
                }
            ]
        }
    if method == "resources/list":
        return {"resources": [{**resource, "name": "Research status"}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and params.get("uri") == URI:
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {"contents": [{**resource, "text": json.dumps(render(state))}]}
    raise KeyError(method)


def main() -> None:
    for line in sys.stdin.buffer:
        reply: dict[str, Any] = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if "id" not in request:
                continue
            reply["id"] = request["id"]
            reply["result"] = respond(request["method"], request.get("params", {}))
        except json.JSONDecodeError:
            reply["error"] = {"code": -32700, "message": "Parse error"}
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Unknown method or resource"}
        except (TypeError, AttributeError, ValueError):
            reply["error"] = {"code": -32602, "message": "Invalid parameters"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
