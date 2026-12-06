---
title: Codex
---

# Codex

The `codex` Stow package connects the Codex CLI to the research instructions and skills used by Claude Code. The common install includes it. On a host already running the Claude setup, install it with:

```bash
bash ~/dotfiles/dotify.sh codex
source ~/.bash/codex_code   # also loaded by new interactive Bash shells
```

## Research sessions

Run `codex-research` in the project directory. It applies the shared `research.config.toml` profile, requests high reasoning effort, and recognizes a project's `CLAUDE.md` wherever Codex would otherwise look for `AGENTS.md`. The model comes from your Codex configuration. Use `codex-research resume` to continue a personal Codex session.

The global `~/.codex/AGENTS.md` points Codex to the deployed Claude engineering conventions, the Fortran and GPU guides, and the project's Claude memory index for handoffs. Plain `codex` also loads this global file. The profile uses Codex's built-in project instruction discovery. [Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md)

The individual links in `codex/.agents/skills/` expose the HPC standards, numerical methods, FoBiS, research verification and related skills to Codex. Edit their sources under `claude/.claude/skills/` once for both clients. The optional `llm-wiki` skill resolves through the existing checkout at `~/llm-wiki`. Add another shared skill by linking its source directory alongside these links and re-stowing. [Codex skill discovery](https://developers.openai.com/codex/skills)

## Terminal status line

The research profile enables a local Python status-line provider for the Codex TUI (tested with CLI 0.174.0). Start a new terminal session after deploying. A logged-in research session can show:

```text
scientist@example.org  gpt-6.2-astra  ~/fortran/solver  main+!?↑2
ctx [█░░░░░░░] 18%  ctx left [███████░] 410,000 tok  5h left [██████░░] 75%
in 125,000  out 900  Σ 125,900
```

- Email comes from the current Codex home's file-based ChatGPT login. Local models and API-key sessions omit it.
- The directory and model follow the displayed thread. Git shows the branch or detached commit, with `+` staged, `!` modified, `?` untracked, `$` stashed and `↑`/`↓` ahead/behind the upstream. Outside a repository the Git field is hidden.
- The `ctx` battery fills as the context window is used. `ctx left` shows the remaining space in tokens when the client supplies the window size and token count. The `5h left` battery shows the rolling five-hour Codex account allowance as a percentage when available.
- `in` and `out` are cumulative thread counters. `Σ` adds them once, including cached input already counted in `in`.

The shared settings live in `codex/.codex/research.config.toml`, and the stdio provider lives in `codex/.codex/statusline.py`. All three research launchers use the profile. For plain `codex` on another machine, launch `codex --profile research` for the same footer. To change the selected footer in the running TUI, open `/statusline`.

## Development workflows

Invoke these skills by name in a Codex prompt. The first four share their instructions, templates and command-line helpers with Claude. The commit-message skill reads the existing Claude command and collects its Git context in the shell.

| Codex invocation | Result |
|---|---|
| `$delegate` | Give pi or opencode a bounded task in a disposable clone, review its patch and rerun the gate. |
| `$night-protocol` | Gate and snapshot each step, track running jobs and prepare the owner's morning commit. In Codex, unattended monitoring needs an active session or a wake facility. |
| `$plan-issue` | Draft, lint and track a GitHub plan using the shared status table and evidence links. |
| `$bug-issue` | Record an investigation, defect or upstream report with reproducer and evidence tiers. Compiler reports use the repository's compiler tracker. |
| `$semantic-commit` | Prepare a Conventional Commits message and changelog preview. Use the existing staged selection, or stage unambiguous session changes when the index is empty. The owner commits. |

## Named OpenAI accounts

Choose a local name for each OpenAI login. For example, with a work account:

```bash
codex-account work login
codex-account work login status
codex-account work
codex-account work resume
```

Each name gets its own `~/.codex-accounts/<name>/` for file-based credentials, session history, databases and project trust. It links the shared instructions and research profile and discovers the same user skills. Use the same name when resuming a Codex session. Cross-account and Claude-to-Codex handoffs use repository files and documented project memory. A name is a local label. Select the intended OpenAI account in the browser at login.

## Local Ollama models

```bash
llm-local-server start --backend ollama
codex-local
# Override the host's interactive model with an installed Ollama tag
CODEX_LOCAL_MODEL=qwen2.5-coder:3b codex-local
llm-local-server stop --backend ollama
```

The launcher selects Codex's native Ollama provider and the host's `OLLAMA_DEFAULT_MODEL`. Use a model and Ollama version that support tool calls through the Responses API. Server lifecycle and GPU selection stay with the [existing server commands](/claude/local-llm). [Codex CLI reference](https://developers.openai.com/codex/cli/reference)

## Deployment details

`dotify.sh` uses Stow's `--no-folding` for this package so a fresh install creates real directories for the client's generated files. The package owns the global instructions, named profile, selected skill links and Bash launchers. Codex manages its writable `config.toml`, credentials, databases and sessions under the user's home.
