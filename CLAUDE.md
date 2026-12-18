# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

Personal dotfiles for Stefano Zaghi — a Linux/WSL2 workstation setup focused on HPC (Fortran/C/MPI), scientific computing (Python), LaTeX, and vim-based development. The primary shell is bash; the editor is vim.

Three machines:

- **adam** — WSL2 workstation, no desktop session.
- **quark** — Chuwi Minibook X N150 running **CachyOS** with a **sway + Noctalia**
  Wayland desktop, migrating to **umbriel** (Noctalia's scrolling compositor) +
  **Luciole** file manager; sway stays as the fallback session. Its desktop configuration lives in the `desktop` package
  (machine-specific, see `machines/quark`).
- **astrobit** — GMKtec NucBox G5 (Intel N97, 12 GB) running **CachyOS**, added
  2026-09-15 to replace a Windows 11 install. It controls the telescopes, so the
  astronomy stack (INDI, KStars, PHD2) is the reason the machine exists and the
  generic user space is configured around it. Desktop is **niri + Noctalia**, not
  sway, so it stows `desktop-astrobit` and never quark's `desktop`. See
  `machines/astrobit`.

## Deployment

Dotfiles are deployed via **GNU Stow** through the `dotify.sh` wrapper:

```bash
# Install stow (once)
sudo pacman -S stow     # quark, astrobit (CachyOS)
sudo apt install stow   # adam (WSL2 / Ubuntu)

# Deploy all packages
bash ~/dotfiles/dotify.sh

# Dry-run (preview changes without applying)
bash ~/dotfiles/dotify.sh --dry-run

# Uninstall (remove all symlinks)
bash ~/dotfiles/dotify.sh --uninstall

# Deploy a specific package only
bash ~/dotfiles/dotify.sh bash vim
```

Each top-level directory is a **stow package** whose internal layout mirrors `$HOME`. For example, `bash/.bashrc` is symlinked to `~/.bashrc`, and `bash/.bash/aliases` to `~/.bash/aliases`.

Machine-specific packages (e.g. `usr/` for desktop files) are listed in `machines/<hostname>` and auto-applied.

## Directory Structure

Each directory is a stow package — internal paths mirror `$HOME`:

- **`bash/`** — Shell config: `.bashrc`, `.bash_profile`, `.inputrc`, `.bash/{aliases,exports,functions,paths,optprogs,claude_code,compilers,prompt}`. The `bd` back-directory completion is vendored at `.bash/completions/bd`.
- **`claude/`** — Claude Code config in `.claude/`: `CLAUDE.md` (global instructions), `settings.json`, `settings.local.json`, `statusline-command.sh`, `commands/`. Secrets (`.credentials.json`, `.env`) are gitignored.
- **`codex/`** — Codex CLI research adapter (`--no-folding`): `.codex/{AGENTS.md,research.config.toml,statusline.py}`, `.agents/skills/*` links into `claude/.claude/skills/`, `skills/semantic-commit/`, and `.bash/codex_code` (`codex-research`, `codex-account`, `codex-local`).
- **`antigravity/`** — Antigravity CLI (`agy`) adapter (`--no-folding`): `.gemini/config/{AGENTS.md,hooks.json,hooks/,agents/,skills/,skills.json}` sharing `claude/.claude/` instructions, hooks, subagents, skills, and `llm-wiki`; `.gemini/antigravity-cli/{research.settings.json,statusline.py}`; `skills/capture-findings/`; and `.bash/antigravity_code` (`agy-research`, `agy-sync-settings`). Full reference: `docs/packages/antigravity.md`.
- **`vim/`** — Vim config: `.vimrc` + `.vim/` directory (per-filetype rc files, colors, ftdetect, plugconf). Plugins managed via vim-plug in `.vim/plugged/` (gitignored).
- **`nvim/`** — Neovim config in `.config/nvim/` (lazy.nvim, Lua), a port of the vim setup that runs **alongside** vim; see "Neovim" below.
- **`git/`** — `.gitconfig`, `.git-templates/` (commit message template + hooks).
- **`modules/`** — Lmod modulefiles in `.modules/` for HPC toolchains (NVIDIA HPC SDK, Intel, AMD, GCC, OpenMPI variants). Load with `module load gcc/15.1.0`.
- **`scripts/`** — Scripts in `.scripts/` (image utils, iso mount, borg backup, `git-health`, etc.) and `.bin/act`. The `bd` script is vendored here. `.scripts/night` is a relative symlink to the night-protocol skill's script (`claude/.claude/skills/night-protocol/scripts/night`), which puts `night commit` / `night clean` on the PATH: edit the script in the skill, never replace the link with a copy. `.scripts/plan-issue` is the same kind of link to the plan-issue skill's script (`claude/.claude/skills/plan-issue/scripts/plan-issue`); `night commit` calls it to sync the plan issue. `.scripts/delegate` links the delegate skill's script (`claude/.claude/skills/delegate/scripts/delegate`): Opus hands a checkable task to a pi executor (or opencode, `--harness opencode`, for OpenCode Zen's free models) in a throwaway `git clone --shared` (`docs/claude/delegate.md`); its smoke suite is `scripts/test-delegate` next to it (`--offline` needs no model). `.scripts/debate` links the debate skill's script (`claude/.claude/skills/debate/scripts/debate`): a multi-party, read-only research debate (live session + agy + codex + registry debaters from `debaters.toml`) held in `debates/<slug>/` of the repo under study, excluded through `.git/info/exclude` (`docs/claude/debate.md`); smoke suite `scripts/test-debate --offline`. Also ships systemd **user** units in `.config/systemd/user/`.
- **`python/`** — `.pythonrc`, `.pylintrc`
- **`miscellanea/`** — `.latexmkrc`
- **`tmux/`** — `.tmux.conf` (mouse on, 50k-line scrollback)
- **`pi/`** — pi coding agent (`pi`, npm `@earendil-works/pi-coding-agent`) config, adam-only via `machines/adam`. Tracks **only** `.pi/agent/models.json` (providers: Ollama — default executor `qwen3.8-unsloth:27b-ud-q4_K_XL`, also `qwen3-coder-unsloth:30b-a3b-q4_K_M`, both imported from GGUFs in `~/models` with the Modelfiles in the delegate skill; a thinking model's entry needs `thinkingLevelMap: {"off": "none"}` or Ollama thinks despite `--thinking off` — plus `llamacpp` :8080 and `ikllama` :8081, whose model id is only the llm-local-server alias); stow links it file-by-file into the real `~/.pi/agent/`. `settings.json` (pi rewrites it), `auth.json` (keys), `sessions/` stay untracked. pi is the headless *executor* that Claude Code (Opus) delegates to. Headless calls need `</dev/null` — `pi -p` otherwise blocks forever reading stdin, emitting nothing — plus `--offline -nc -ns -ne -np --no-session` for a clean ~1.6k-token system prompt. Ollama's real context is what `ollama ps` shows (32768 here); keep `contextWindow` in sync with it, or pi overruns a window Ollama truncates silently.
- **`usr/`** — Desktop application entries in `.local/share/applications/` (machine-specific, see `machines/`)
- **`desktop-astrobit/`** — astrobit's Wayland desktop (**niri** + foot + Sunshine), machine-specific via `machines/astrobit`. `desktop-astrobit/system/` is **not** a stow path — root-owned files (WiFi power-save, virtual EDID) installed by `~/.scripts/astrobit-system-install`. Sunshine's `sunshine_state.json` and `credentials/` are gitignored: web-UI password, TLS keypair and pairing state. niri's config is modular: `.config/niri/config.kdl` is nothing but `include` lines pointing at `.config/niri/cfg/*.kdl`, and both levels are tracked. Its `foot.ini` is **not** quark's: colours are inlined (Solarized) instead of pulled from a Noctalia-generated theme, and `term=xterm-256color` because the `foot` terminfo is missing on the remote HPC hosts. Editing backups (`*.bak`) stay untracked in `~/.config/`.
- **`desktop/`** — quark's Wayland desktop (sway + Noctalia + foot + Qt), machine-specific via `machines/quark`. Holds only *authored* config; Noctalia's generated theme files are gitignored on purpose (see below). `desktop/system/` is **not** a stow path — it carries root-owned files installed by `~/.scripts/quark-desktop-install`.

## Commit Convention

Commits use **Conventional Commits** (enforced by the git commit template at `git/.git-templates/git_commit_message_template`):

```
<type>(<scope>): <description>
```

Types: `feat`, `fix`, `build`, `ci`, `test`, `docs`, `refactor`, `perf`, `style`, `chore`, `revert`. GPG signing is enabled for commits and tags.

## Claude Code / Ollama Setup (`bash/.bash/claude_code`)

This file (sourced by `~/.bashrc`) configures Claude Code over four `llm-local-server` backends (three local engines plus the NVIDIA translation proxy) and several cloud providers:

- **`claude-local`** — default backend (Ollama). Override with `--backend llama` or `--backend ikllama`.
- **`claude-local --backend llama`** — mainline llama.cpp server (port 8080).
- **`claude-local --backend ikllama`** — ik_llama.cpp fork (port 8081); aggressive CPU/hybrid optimizations and newer quant types (IQ4_KS, IQ2_KS), faster on MoE models that spill to RAM.
- **`claude-sonnet`** / **`claude-opus`** / **`claude-plan`** — Cloud Anthropic API
- **`claude-iac`** / **`claude-cfd-cnr`** / **`claude-cfd-iac`** / **`claude-soma`** — extra subscription accounts (IAC institute team, shared seat `claude01@iac.cnr.it`; IAC CNR CFD HPC scientists' team, two seats: `stefano.zaghi@cnr.it` and `s.zaghi@iac.cnr.it`; SOMA srl, `stefano.zaghi@somatwin.com`), each in its own `CLAUDE_CONFIG_DIR` (`~/.claude-iac`, `~/.claude-cfd-cnr`, `~/.claude-cfd-iac`, `~/.claude-soma` — not `~/.claude-science`, which belongs to another tool). Only credentials and `.claude.json` are per-account; instructions, skills, agents, hooks, plugins, settings and `projects/` (memory + transcripts, so `--resume` crosses accounts) are symlinks into `~/.claude`. First use: `claude-<acct> login`. Renamed 2026-10-14 from `claude-cnr` / `claude-cnr-iac`: the old names now only print the new ones (never reuse them), and the first run of a new name moves the old dir and leaves a symlink so pre-rename sessions keep working.
- **`ai-usage [tool|acct...]`** (`scripts/.scripts/ai-usage`) — 5h / 7d used % and reset ETA for every subscription on the host: Claude (`~/.claude` = `personal`, plus each `~/.claude-<name>` with credentials), Codex (`~/.codex`, `~/.codex-accounts/<seat>`) and agy (`~/.gemini/antigravity-cli`), each from the endpoint behind the tool's own usage screen. `AI_USAGE_SKIP` (default `claude:iac`) hides accounts. Read-only on purpose: it never refreshes a token, because Claude Code and Codex rotate the refresh token and arbitrate races between their sessions, and a second refresher could kill a live login. An expired account is reported as such; one session of that tool renews it (agy tokens last 1 h, so agy shows only within an hour of use; its quota is one 5 h pool per provider, Gemini and Claude, and its row shows the busiest).
- **`claude-zai`** — Z.ai cloud provider (GLM models, Anthropic-compatible endpoint)
- **`claude-nvidia`** — NVIDIA hosted catalog (build.nvidia.com). Unlike the other cloud wrappers its endpoint is OpenAI-only (`/v1/messages` 404s), so it runs through a local Anthropic→OpenAI proxy managed as a fourth `llm-local-server` backend (`nvidia`, port 8787). `nvidia-models [filter]` lists the served catalog. **Working but parked:** NVIDIA's shared NVCF capacity gives multi-minute stalls on individual requests (measured 2026-09-15: same request 3 s, then no response in 55 s, then 200 OK), which makes an interactive agent unworkable. Kept for large models on one-off non-interactive questions; prefer `claude-local` for daily work. Tool calling through the translation proxy is **untested** — every tool request hit the latency window.
- **`llm-local-server start|stop|restart|status --backend <name>`** — manage a specific server
- **`claude-help`** — print the full quick-reference

`claude-local` auto-starts the requested backend and stops any other local backend that's running, so only one of ollama/llama/ikllama is live at a time. The `nvidia` backend is exempt from that eviction — it holds no VRAM, so it coexists with a running local engine. The backend is always a `--backend <name>` flag, never positional. Shared state lives in `~/.bash/claude_code`; machine-specific overrides (GPU IDs, binary paths, model defaults) in `~/.bash/claude_code.local`.

## Claude Code Skills (`claude/.claude/skills/`, `~/.scripts/skills-apply`)

Skills in `~/.claude/skills/` are managed declaratively across machines via
three lanes — three structurally different lifecycle owners, one driver
script. Full design in `claude/.claude/skills/README.md`.

### The three classes

| Class | Owner | Declared in | Examples |
|---|---|---|---|
| **A. Custom user-authored** | git + stow | `claude/.claude/skills/<name>/` (real source dirs) | `fobis`, `research-lookup`, `markdown-mermaid-writing`, `markitdown`, `scientific-writing`, `remotion-infographics` |
| **B. Plugin / marketplace** | `claude plugin` CLI | `settings.json` → `enabledPlugins` | `frontend-design`, `skill-creator`, `cli-anything`, `document-skills` |
| **C. Third-party loose** | upstream installers | `claude/.claude/skills/manifest.toml` | `pdf-deps` (`.venv`), `book-to-skill`, `stop-slop` |

Per-host filtering of class C: `machines/<hostname>.skills` (one skill name
per line; blanks and `#` comments allowed). Missing file = install every
manifest entry. Class A stows everywhere (cheap source-only); class B is
host-uniform via `settings.json`.

### `skills-apply` interface

```bash
skills-apply install          # install everything declared (idempotent)
skills-apply update           # update every installed skill
skills-apply status           # show installed-vs-declared for all three classes
skills-apply remove <name>    # uninstall one skill (plugin or manifest)
```

Restart Claude Code after `install` or `update` so plugin changes load.

### Adding a new skill

- **Class A** (custom): drop `claude/.claude/skills/<name>/` with at least a
  `SKILL.md`, `git add`, `bash dotify.sh claude`. New symlink at
  `~/.claude/skills/<name>/` is immediate.
- **Class B** (plugin): `claude plugin install <name>@<marketplace>`, confirm
  `settings.json` `enabledPlugins` was updated, commit. Other hosts pick it
  up via `skills-apply install`.
- **Class C** (loose): add `[skills.<name>]` block to `manifest.toml` with
  `check` / `install` / `update` / `uninstall` shell commands. Add the name
  to each `machines/<host>.skills` that should sync it. The dotfiles own
  the *recipe*; the upstream installer owns the *work* — do NOT vendor
  install logic, wrap it.

### Things to know when editing

- `~/.claude/skills/` should only ever contain symlinks once the machinery
  is in place. A real directory there is a drift signal — either it is a
  not-yet-migrated class-A skill or a stale copy that should be removed.
- `~/.claude/settings.json` is meant to be a stow symlink, but Claude Code
  (and third-party installers) rewrite it by *replacing* the file, which
  leaves a plain file that silently diverges. `dotify.sh claude` detects
  this and stops with a diff; pull the live changes into the dotfile, then
  `rm` the plain file and re-stow. The dotfile is the source of truth —
  pull changes into the dotfile, never the other way.
- `skills-apply remove` does NOT rewrite `settings.json` or `manifest.toml`
  — it just runs the uninstall command and prints a warning that you must
  edit the declaration file by hand to make the removal persistent.
- The script uses `python3 -m tomllib` (Python 3.11+) for manifest parsing;
  the `claude` CLI is the only other hard dependency.

## Claude Code Custom Slash Commands (`claude/.claude/commands/`)

Custom slash commands are plain markdown files under
`claude/.claude/commands/`, deployed by stow as symlinks into
`~/.claude/commands/`. Lifecycle is identical to class-A custom skills —
no installer, no machinery, just git + stow.

| Command | Purpose |
|---|---|
| `/semantic-commit` | Generate Conventional Commits-formatted message from staged diff; if nothing is staged, first stage the session's own files by explicit path (`all` in the args allows `git add -A`). Never commits, no `Co-authored-by`; staged diff capped at 1500 lines; warns when a night-protocol night is open |
| `/capture-findings` | Capture session findings into repo docs / repo `.claude/` / global `~/.claude/CLAUDE.md` |

Each file is YAML front-matter (`description`, `allowed-tools`) plus a
prompt body. Lines starting with `` !` `` are shell substitutions evaluated
at invocation time.

### Adding a new slash command

```bash
vim ~/dotfiles/claude/.claude/commands/<name>.md
cd ~/dotfiles && git add claude/.claude/commands/<name>.md
bash dotify.sh claude
```

`/<name>` is then available on this host immediately and on other hosts on
their next `git pull && bash dotify.sh claude`.

## Git Integrity Scanning (`~/.scripts/git-health`)

Report-only detector for repositories damaged by an unclean WSL2/host shutdown.
An abrupt reset can lose unflushed writeback while leaving metadata intact, so
git sees zero-length object files it believes are present and dies on every
read and write that touches them (`fatal: bad object HEAD`). Full rationale,
recovery playbook and design notes: `scripts/.scripts/git-health.md`.

| File | Deployed to | Role |
|---|---|---|
| `scripts/.scripts/git-health` | `~/.scripts/git-health` | The scanner. Report-only, usable by hand. |
| `scripts/.scripts/git-health-boot` | `~/.scripts/git-health-boot` | Dirty-boot gate — runs the scanner only after an unclean shutdown |
| `scripts/.config/systemd/user/git-health-boot.service` | `~/.config/systemd/user/` | systemd **user** unit; arms a marker at start, disarms at clean stop |

```bash
git-health                 # every repo under $HOME (slow)
git-health -d 7            # only repos touched in the last 7 days (fast)
git-health -r ~/fortran    # limit to one tree
git-health --deep          # additionally run `git fsck`
```

Exit status: `0` all healthy, `1` at least one suspect, `2` usage error.

Enable the automatic post-crash check once per host:

```bash
systemctl --user daemon-reload
systemctl --user enable --now git-health-boot.service
journalctl --user -u git-health-boot -b     # read the results
```

### Things to know when editing

- **It never repairs, and must stay that way.** Repair needs judgement: during
  the 2026-07-31 incident that motivated this, 4 of 13 "orphaned" empty objects
  were blobs staged but not committed — the working-tree files were the only
  surviving copies. An unattended fixer would have destroyed real work.
- The unit enforces this structurally, not by good intentions: `ProtectHome=read-only`
  means the scan *cannot* modify a repository. Do not relax it.
- `SuccessExitStatus=0 1` is load-bearing — exit 1 means "suspect repos found",
  a report rather than a unit malfunction.
- The marker must live in `$XDG_RUNTIME_DIR`, not plain `/run`: a *user* unit
  writing to root-owned `/run` gets EACCES, the marker never appears, and every
  boot then looks clean while no crash is ever detected.
- Both scripts `trap '' PIPE` — a downstream `| head` would otherwise turn the
  0/1 healthy/suspect status into a SIGPIPE 141 that systemd misreports.

## Remote Claude Sessions (`~/.scripts/claude-remote`)

Runs Claude Code inside tmux (screen as fallback) so a session survives SSH
disconnects; reattach from another host with `claude-remote -H wsl-adam attach`
(quark → adam over Tailscale). Usage and rationale: `scripts/.scripts/claude-remote.md`.

### Things to know when editing

- **Remote commands get the system PATH only.** `~/.bashrc` returns at its PS1
  guard before `~/.bash/paths` runs, so `ssh host cmd` and `bash -lc cmd` see
  neither `~/.scripts` nor `~/.local/bin` (where `claude` lives). The script
  prepends those dirs itself and `-H` calls the remote copy by absolute path.
  Do not "fix" this by loosening the `.bashrc` guard.
- `claude` is typed into the session's interactive shell (`send-keys`), not run
  as the pane command: that is what makes the `claude-*` wrappers available
  and keeps the session alive after `/exit`.
- `-H` must not need tmux locally — quark has neither tmux nor screen.

## HPC Lmod Environments

Environment toolchains are managed via Lmod (install: `yay -S lmod` on Arch —
it is an AUR package — or `sudo apt install lmod` on Ubuntu/WSL2).
Modulefiles live in `modules/.modules/` (deployed to `~/.modules/` via stow).
Lmod is initialised in `bash/.bash/exports` with `MODULEPATH=$HOME/.modules`.

```bash
module avail                         # list all modules
module load gcc/15.1.0               # load GCC 15.1.0
module load nvhpc/24.11              # load NVIDIA HPC SDK 24.11
module load openmpi/5.0.7-gnu14.2.0  # load OpenMPI
module list                          # show loaded modules
module purge                         # unload everything
```

The bash prompt reflects loaded modules: `env {gcc/15.1.0 openmpi/5.0.7-gnu14.2.0}`.

### Adding a new modulefile

Create `modules/.modules/<name>/<version>.lua`. The file is immediately visible to
Lmod (no re-stow needed — the directory is already a symlink into the repo).
Conventions to follow:

- Always guard the install path with `isDir(root)` / `LmodError(...)`.
- Use `family("compiler")` for compiler modules so only one is active at a time.
- Set `CC` / `CXX` / `FC` / `F77` / `F90` env vars for compiler modules.
- For NVHPC modules on WSL2: prepend `/usr/lib/wsl/lib` to `LD_LIBRARY_PATH`
  and set `UCX_MEMTYPE_CACHE=n`.
- Use `pathJoin(root, "subdir")` (not string concatenation) for portable paths.

Minimal compiler template:

```lua
whatis("Toolchain name and version")
help([[Longer description — install path, what is included, WSL2 notes.]])

local root = "/path/to/install"
family("compiler")

if not isDir(root) then
  LmodError(root .. " not found")
end

prepend_path("PATH",            pathJoin(root, "bin"))
prepend_path("LD_LIBRARY_PATH", pathJoin(root, "lib"))
prepend_path("MANPATH",         pathJoin(root, "share/man"))

setenv("CC",  "gcc")
setenv("CXX", "g++")
setenv("FC",  "gfortran")
setenv("F77", "gfortran")
setenv("F90", "gfortran")
```

Verify with `module avail` and `module load <name>/<version>`.

## quark Desktop (`desktop/`, sway + Noctalia)

quark runs CachyOS with sway and the **Noctalia** desktop shell (bar, launcher,
notifications, lock screen — it replaced waybar). Noctalia renders a colour palette
into config files for other applications through a *template* system, which is what
keeps the terminal, GTK, Qt, btop and sway borders on one coherent theme.

### Authored vs generated — the rule that matters

Only *authored* files are tracked. Every path below is regenerated by Noctalia on
each `templates-apply` and is **gitignored**:

```
~/.config/sway/noctalia              ~/.config/gtk-3.0/noctalia.css
~/.config/umbriel/noctalia.toml      ~/.config/luciole/colors.toml
~/.config/foot/themes/noctalia       ~/.config/gtk-4.0/noctalia.css
~/.config/alacritty/themes/*.toml    ~/.config/qt6ct/colors/noctalia.conf
~/.config/btop/themes/*.theme        ~/.config/starship.toml
```

Tracking them would put palette churn in git, and — worse — a stow *directory*
symlink would make Noctalia write its output straight into the repo. This is why
`desktop/` deliberately contains individual files (`.config/sway/config`) rather
than whole directories: stow then links file-by-file and the generated siblings
stay outside the repo as real files. **Do not add a directory to `desktop/` whose
sibling files Noctalia writes.**

### Enabling templates is a GUI-only step

The enabled-template set has no supported `settings.toml` representation — a
hand-written `[templates]` section is rejected by `noctalia config validate`. It
must be enabled once, by hand, in Noctalia's settings → Templates:
`gtk3, gtk4, qt, foot, alacritty, btop, sway, umbriel, luciole`.

### Switching palettes: `noctalia-retheme`

    noctalia-retheme --list                 available schemes + current
    noctalia-retheme builtin Nord           switch
    noctalia-retheme community Solarized    switch back
    noctalia-retheme                        re-apply current + patches

It wraps two daemon quirks that otherwise leave a half-themed desktop:

1. **`color-scheme-set` does not reload the daemon.** It persists the choice and
   `color-scheme-get` immediately reports the new scheme, but templates keep
   rendering from the *previously loaded* palette. The wrapper issues
   `noctalia msg config-reload` after switching.
2. **`templates-apply` returns `ok` before writing.** Rendering is asynchronous and
   `~/.config/sway/noctalia` is consistently written last. The wrapper waits for the
   generated files' checksums to settle — content hashing, not mtime, because
   Noctalia skips rewriting a file whose content would be unchanged.

It then re-applies a local patch that Noctalia would otherwise clobber:
**`noctalia-qt-dim-disabled`** — Noctalia emits qt6ct's `disabled_colors`
byte-identical to `active_colors`, so disabled widgets look enabled. It blends the
foreground roles toward the background, leaving background roles untouched.

**Editors must not depend on the terminal's ANSI palette.** Noctalia lifts ANSI 8
(bright black) above the background in every palette; a 16-colour colorscheme that
paints `Normal` from it (the old altercation solarized) becomes unreadable. vim uses
`vim-solarized8` + `termguicolors`, nvim `solarized.nvim` in 24-bit. Do not
reintroduce a `bright0` patch — it was removed because any template render outside
`noctalia-retheme` silently reverted it.

Full rationale, contrast measurements and revert paths:
`desktop/.config/noctalia/patches/README.md`.

### Root-owned parts: `quark-desktop-install`

`desktop/system/` is outside the stow tree (excluded by `desktop/.stow-local-ignore`).
Run `~/.scripts/quark-desktop-install` after stowing to install the touchpad hwdb
entry and verify the fuzz landed. Idempotent.

The hwdb sets `fuzz=8` on the multitouch axes (35/36) that upstream leaves at 0 —
without it the pointer drifts under a resting finger. libinput reads fuzz **only at
device init**, so `swaymsg reload` does not apply it; the script runs
`udevadm trigger`, otherwise a relogin is needed.

### Not themeable

**Google Chrome.** No Noctalia template exists or can exist — Firefox works only via
Pywalfox's extension + native host, and Chrome's UI is not styleable by external
config. `desktop/.config/chrome-flags.conf` gets it as far as native Wayland (sharper
at the 1.5x scale) plus GTK4 integration, so it follows `adw-gtk3-dark`. Its tab strip
will not be Solarized.

## Neovim (`nvim/`)

Neovim is installed and configured **alongside** vim. The vim setup stays
exactly as it is; the two editors share no mutable state. Full description,
migration table and key map: `docs/packages/nvim.md`.

```bash
~/.scripts/install-nvim         # pinned nvim (sha256-checked) + rg, fd, tree-sitter CLI
bash ~/dotfiles/dotify.sh nvim  # link ~/.config/nvim
```

### Things to know when editing

- **Never couple the two configs.** No `source ~/.vimrc`, no `~/.vim` on
  nvim's runtimepath, no `undodir` pointing at `~/.vim/undo`. vim-plug on a
  shared `~/.vim/plugged` would race, and yegappan/lsp is Vim9script.
  `$EDITOR`, git `core.editor` and difftool stay `vim`.
- One spec per plugin (family) in `lua/plugins/`; plugins on trial live in
  `extras.lua`. Commit `lazy-lock.json` whenever it changes.
- No mason: LSP servers come from `~/.scripts/install-vim-lsp.sh` and are
  shared with vim. `nvim-lspconfig` is only a source of `lsp/*.lua` defaults.
- No icons: the terminal font has no Nerd Font glyphs, so every new plugin
  must be configured with ASCII/Unicode (`icons_enabled`, `use_icons`,
  `nerd_font`, …).
- Per-filetype *options* go in `after/ftplugin/` (the runtime ftplugin would
  override `ftplugin/`); only variables the runtime must read early
  (`b:fortran_fixed_source`) go in `ftplugin/`.
- The treesitter FileType autocmd runs after the filetype plugins, so its
  folds win wherever a parser has fold queries. LaTeX is excluded from
  treesitter highlighting on purpose (vimtex).
- Rename is `,lr`, not `,rn`: `,r` is grep and must not wait `timeoutlen`.
- Headless testing needs care: `VeryLazy` never fires without a UI (load the
  plugin explicitly), and `feedkeys(..., "x")` leaves insert mode before
  async LSP completion replies.

## Adding New Dotfiles

### File in an existing package

Place the file at the mirrored path inside the package directory, then re-stow:

```bash
# Example: new bash helper
cp my-helper ~/dotfiles/bash/.bash/my-helper
bash ~/dotfiles/dotify.sh bash     # idempotent, safe to re-run
```

### New stow package

1. Mirror the `$HOME` layout inside a new top-level directory:

   ```bash
   mkdir -p ~/dotfiles/foo/.config/foo
   cp ~/.config/foo/config ~/dotfiles/foo/.config/foo/config
   ```

2. Add the package name to `PACKAGES` in `dotify.sh`.

3. Deploy and commit:

   ```bash
   bash ~/dotfiles/dotify.sh foo
   git add dotify.sh foo/
   git commit
   ```

### Machine-specific package

Add the package name to `machines/<hostname>` (one name per line).
`dotify.sh` reads this file automatically after the common packages.

## Vim Key Conventions

- **Leader**: `,`
- **Plugins**: vim-plug (`~/.vim/plugged/`); update with `:PlugUpdate`
- **Color scheme**: Solarized dark
- **Tabs**: 3 spaces, expanded (4 for Python, per ftplugin)
- **Navigation**: `<C-Right>`/`<C-Left>` next/prev buffer · `qq` close buffer (Bdelete) · `<F2>` toggle wrap · `<leader><leader>{s,w,j,k,h,l}` easymotion jumps
- **Finders (fzf.vim)**: `<leader>f` files · `<leader>b` buffers · `<leader>r` ripgrep · `<leader>t` tags · `<leader>h` history · `<leader>/` lines
- **LSP (yegappan/lsp)**: `gd` goto-def · `gr` refs · `K` hover · `<leader>lr` rename · `<leader>la` code-action · `<leader>lf` format · `[d`/`]d` prev/next diagnostic · `<Tab>` completion
- **Git (fugitive + gitgutter)**: `<leader>gs` status · `<leader>gb` blame · `<leader>gd` diff · `<leader>gl` log · `<leader>gc` commit · `<leader>gp` push · `]c`/`[c` next/prev hunk · `<leader>gh` preview · `<leader>ga` stage · `<leader>gu` undo hunk
- **No prefix collisions.** A `<leader>x` map must not be a prefix of another (`,r` vs `,rn`, `,h` vs `,hp`): vim then waits `timeoutlen` on the short one. vim and nvim share the same keymap.
- **plugconf naming.** `vim/.vim/plugconf/<name>.vim` must match the plugin's *directory* name (`vim-fugitive.vim`), or it is silently skipped; on-demand plugins (`'for'`/`'on'`) are invisible to plugconf and are configured in `.vimrc`. `mapleader` must stay before `plug#begin`.
- **LSP servers**: `fortls` (Fortran), `basedpyright` (Python), `texlab` (LaTeX), `bash-language-server` (bash). Install via `~/.scripts/install-vim-lsp.sh`.
- **ALE** handles linting (ruff, gfortran, shellcheck) and formats Python on save via `ruff_format`. LSP diagnostics are separate (`let g:ale_disable_lsp = 1`).
- Trailing whitespace and multiple blank lines are auto-stripped on save for most filetypes
