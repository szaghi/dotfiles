---
title: Antigravity CLI
---

# Antigravity CLI

The `antigravity` Stow package connects the Antigravity CLI (`agy`) to the shared engineering instructions, HPC and scientific knowledge base, `llm-wiki` bundles, subagents, hooks, and workflow skills authored under `claude/`. The common install includes it. On a host already running the Claude setup, deploy it with:

```bash
bash ~/dotfiles/dotify.sh antigravity
source ~/.bash/antigravity_code   # also loaded by new interactive Bash shells
agy-sync-settings                 # optional: merge Solarized theme + status line into settings.json
```

## Research sessions

Run `agy-research` in the project directory. It requests `high` reasoning effort (`AGY_EFFORT` overrides the default) and overlays `~/.gemini/antigravity-cli/research.settings.json` via `--settings` without touching your saved `~/.gemini/antigravity-cli/settings.json`. Use `agy-research -c` (or `--resume`) to continue a conversation.

To apply the Solarized dark theme and custom status line to plain `agy` invocations as well, run `agy-sync-settings` once per host: it merges `$schema`, `colorScheme`, and `statusLine` into `~/.gemini/antigravity-cli/settings.json` while preserving live keys (`trustedWorkspaces`, model choices, and permission grants).

## Shared knowledge base and skills

- **Global rules (`~/.gemini/config/AGENTS.md`)** remain always active across turns and compactions, summarizing the analytic-peer interaction contract, review priorities, FoBiS 3.8+ build rules, commit policy, project handoffs via `~/.claude/projects/<project>/memory/MEMORY.md`, and the HPC reference skills.
- **Startup injection (`research-context` hook)** automatically reads `~/.claude/CLAUDE.md` at `SessionStart`, appends `~/.claude/CLAUDE-fortran.md` and `~/.claude/CLAUDE-gpu.md` when the workspace is under `~/fortran/`, and loads a repository's `CLAUDE.md` when no `AGENTS.md` or `GEMINI.md` is present. Edit the instruction sources in `claude/.claude/` once for Claude Code, Codex, and Antigravity.
- **Skills and `llm-wiki` (`~/.gemini/config/skills/` and `skills.json`)**: the 30 Class-A skills from `claude/.claude/skills/` (the 13-skill HPC reference/applied/theory/workflow fleet, `fobis`, `llm-wiki` pointing at `~/llm-wiki`, `ai-research-verification`, `python-conventions`, `verbatim-edit`, `research-lookup`, `scientific-writing`, `blog`, `markitdown`, `markdown-mermaid-writing`, `remotion-infographics`, `darktable-*`) are linked directly into `~/.gemini/config/skills/`. `~/.gemini/config/skills.json` also scans `~/.claude/skills` (excluding `synced`) so per-host Class-C skills installed by `skills-apply` (`stop-slop`, `mattpocock-skills`, `book-to-skill`, `latex-document-skill`, `remotion-best-practices`) appear automatically without a second manifest.
- **Custom subagents (`~/.gemini/config/agents/`)**: `correctness-reviewer`, `blog-code-checker`, and `blog-prose-reviewer` share the roles defined in `claude/.claude/agents/` mapped onto Antigravity's native tool grants (`read_file`, `edit_file`, `run_command`, `manage_task`).

## Lifecycle hooks

`~/.gemini/config/hooks.json` registers three global hooks:

| Hook | Event | Script | Effect |
|---|---|---|---|
| `research-context` | `SessionStart` | `hooks/load_context.py` | Injects `~/.claude/CLAUDE.md`, path-gated `CLAUDE-fortran.md` and `CLAUDE-gpu.md` under `~/fortran/`, and workspace `CLAUDE.md` fallback |
| `no-ai-coauthor` | `PreToolUse` (`run_command`) | `hooks/no_ai_coauthor.py` | Blocks `git commit` commands carrying an AI `Co-authored-by` trailer (`claude`, `anthropic`, `copilot`, `openai`, `chatgpt`, `gemini`, `antigravity`, `cursor`) |
| `context-memory-guard` | `PreInvocation` | `hooks/context_memory_guard.py` | Reads context usage written by `statusline.py` and injects a one-shot reminder at `AGY_MEMORY_GUARD_PCT` (default `60%`) to persist findings before `/compact`; re-arms automatically once usage drops below the threshold |

## Terminal status line

`research.settings.json` runs `antigravity/.gemini/antigravity-cli/statusline.py` in the Solarized dark 256-colour palette:

```text
Pro │ Gemini 4 Carbon (Medium) │ ~/fortran/ADAM │ main+!↑1 │ ctx [█░░░░░░░] 14% │ left 901,120 tok │ in 88,244 out 61,074 Σ 149,318
```

- Plan tier, active model (with reasoning effort when not already part of the display name), and `~`-shortened working directory come from `agy`'s status JSON payload.
- Git shows the branch or detached commit with `+` staged, `!` modified, `?` untracked, `$` stashed, and `↑`/`↓` ahead/behind upstream (`git status --porcelain=v2`, 0.4 s deadline).
- `ctx` renders an eight-cell battery coloured green/yellow/orange/red by consumption and writes `$XDG_RUNTIME_DIR/agy-ctx/<session_id>.pct` for `context-memory-guard`. `left` reports remaining window tokens; `in`, `out`, and `Σ` show cumulative session token totals.

## Development workflows

All shared development workflows and slash-command adapters are exposed as skills:

| Invocation | Result |
|---|---|
| `delegate` | Hand pi or opencode a bounded, checkable task in a throwaway clone (foreground or background `run_command`), review the patch, and rerun the gate. |
| `night-protocol` | Gate and snapshot each verified step via `night`, combining background `run_command` tasks with `schedule` fallback timers, and prepare the morning commit handoff. |
| `plan-issue` | Draft, lint, and update a GitHub plan issue through the shared status-table script. |
| `bug-issue` | File and track an investigation, defect, upstream bug, or compiler-bug entry with reproducer and claim tiers (`T0`–`T3`). |
| `semantic-commit` | Collect repository Git state, stage unambiguous session files when the index is empty, and print a Conventional Commits message plus changelog preview for the owner to commit. |
| `capture-findings` | Harvest durable findings from the session and branch across repo docs, repo agent config, global `CLAUDE.md`, and project memory, waiting for approval before any edit. |

## agy as a debater

The [`debate`](/claude/debate) skill runs agy headless as a read-only debater:
`agy --mode plan --output-format json -p <prompt>`, resumed with `--conversation <id>`. The prompt
must be the last argument, since `-p` takes the next token as its value. Headless plan mode denies
every shell command, and a denial ends the turn, so debate prompts tell agy to use only its
file-reading tool. agy's `read_file` reads PDFs natively. Without `--mode plan`, headless `-p`
auto-approves file writes and shell commands.

## Deployment details

`dotify.sh` deploys `antigravity` with Stow's `--no-folding` flag so `~/.gemini/`, `~/.gemini/config/`, and `~/.gemini/antigravity-cli/` stay real directories. Antigravity writes its own OAuth state (`config.json`, mode `0600`), installation ID, conversation transcripts, logs, and writable `settings.json` outside the repository alongside the stowed links.
