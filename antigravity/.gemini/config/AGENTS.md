# Stefano's research environment

`~/.claude/CLAUDE.md` holds the shared engineering conventions, analytic-peer
interaction style, compiler environments, review priorities (`correctness ->
numerics -> memory -> MPI -> GPU -> architecture -> portability`, never style
nits), FoBiS 3.8+ double-dash build rules, and commit policy (Conventional
Commits, never an AI `Co-authored-by`, never `git commit` or `--amend` unless
explicitly asked, no GPG from agents). The `research-context` `SessionStart`
hook injects `~/.claude/CLAUDE.md` at startup, adds `~/.claude/CLAUDE-fortran.md`
and `~/.claude/CLAUDE-gpu.md` for workspaces under `~/fortran/`, and loads a
repository's `CLAUDE.md` when no `AGENTS.md` or `GEMINI.md` overrides it. If a
compaction drops those injected files or you cross into `~/fortran/` mid-session,
re-read them directly.

Follow applicable repository and subdirectory `AGENTS.md`, `GEMINI.md`, and
`CLAUDE.md` instructions. For a handoff from Claude Code or Codex, consult the
current project's `~/.claude/projects/<project>/memory/MEMORY.md` when present,
verifying the project path before relying on any entry.

The shared skills and `llm-wiki` bundles point to the same sources used by
Claude Code and Codex. Consult the matching standard skill
(`fortran-2023-standard`, `mpi-5.0`, `openmp-6.0`, `openacc-3.4`,
`iso-c-9899-2024`, `iso-cpp-2023`, `cuda-programming`) rather than answering
conformance questions from memory, `hpc-numerics` for algorithmic and stability
analysis, `hpc-index` when routing across HPC layers, `python-conventions`
before writing or reviewing Python, `verbatim-edit` for byte-exact changes, and
`ai-research-verification` before trusting agent-produced numerical claims.
