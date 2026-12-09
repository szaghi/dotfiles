---
name: capture-findings
description: Harvest durable session and branch findings, classify them across repository docs, repository agent instructions, global CLAUDE.md, and project memory, and wait for approval before editing.
---

# Capture findings

Read the [shared capture-findings command](workflow.md) for finding criteria,
the four destination classes (`1`, `2`, `3a`, `3b`), deduplication rules, the
approval block format, and non-goals.

Claude expands the command's Repo Context block at invocation. In Antigravity or
Codex, collect that context first with read-only Git and filesystem checks from
the repository root (branch, merge-base against the default branch, staged and
unstaged diff stats, branch commits since merge-base, presence of `CLAUDE.md`,
`AGENTS.md`, `.claude/`, `docs/`, `README.md`, `~/.claude/CLAUDE.md`, and
matching `~/.claude/projects/*/memory/MEMORY.md`).

Present the per-finding blocks and summary table, then stop and wait for explicit
approval before writing or editing any file. Never run `git add` or `git commit`.
