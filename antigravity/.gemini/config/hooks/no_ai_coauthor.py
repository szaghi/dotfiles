"""PreToolUse hook (run_command): block git commits carrying an AI Co-authored-by trailer."""

from __future__ import annotations

import json
import re
import sys

COMMIT = re.compile(r"\bgit\b[^|;&]*\bcommit\b")
AI = r"[^\n]*(claude|anthropic|copilot|openai|chatgpt|gemini|antigravity|cursor)"
AI_TRAILER = re.compile(
    rf"(^\s*co-authored-by:{AI})|(--trailer[=\s]+[\"']?co-authored-by[:=]{AI})",
    re.IGNORECASE | re.MULTILINE,
)


def has_ai_coauthor(command: str) -> bool:
    """Return True when a git commit command carries an AI co-author trailer."""
    return bool(COMMIT.search(command) and AI_TRAILER.search(command))


def main() -> int:
    """Evaluate PreToolUse payload on stdin and emit strict protojson decision."""
    try:
        raw = sys.stdin.read()
        event = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print('{"allowTool": true}')
        return 0

    args = ((event.get("toolCall") or {}).get("args")) or {}
    command = args.get("CommandLine") if isinstance(args, dict) else ""
    if isinstance(command, str) and has_ai_coauthor(command):
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": (
                        "BLOCKED: this commit message carries an AI Co-authored-by trailer. "
                        "Remove the trailer; AI co-authorship is not recorded in Stefano's commits."
                    ),
                }
            )
        )
        return 0

    print('{"allowTool": true}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
