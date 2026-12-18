---
title: Multi-party debates
---

# Multi-party debates

Brainstorming a research question with Claude Code, Codex and agy in three separate sessions does not
work: none of them sees the others' arguments, and you end up relaying text. `debate` puts them in one
debate. You pick the debaters (two at least: the live Claude session, `agy`, `codex`, a headless
Claude, and any added later through a registry). Every debater reads the sources itself, read-only, in
simultaneous rounds. The result is a ledger of verbatim turns plus a claims table with checked evidence
pointers. You review it, then plan and implement separately. Sources: `claude/.claude/skills/debate/`
(`SKILL.md`, `debaters.toml`, `scripts/debate`, `scripts/test-debate`); plan and spike evidence in
[szaghi/dotfiles#5](https://github.com/szaghi/dotfiles/issues/5).

## Why this shape

- **A script over Bash, no MCP server, no ACP bridge.** The live session drives the debate, so nothing
  has to call back into Claude, and long rounds run as background Bash jobs. Read-only is enforced by
  each harness (measured, below) without ACP's client-side permission mediation.
- **Pointers, not paraphrase.** Debaters share positions and `S<n>:L<a>-L<b>` citations, never one
  debater's summary of a source. Each opens the source itself.
- **Simultaneous, sealed rounds.** Round *k* sees rounds before *k* and none of round *k*. The live
  session submits its turn *before* any other round-*k* turn exists, so it cannot tailor its argument.
  Round 1 is blind for everybody.
- **The script, not a debater, writes the record.** Turns are appended verbatim; the session that runs
  the debate is also a party to it, so it never summarizes the others in place of the ledger.
- **Disagreement survives.** Nothing is settled by vote. With two rounds, objections raised in round 2
  end as `disputed-unanswered`.

```mermaid
sequenceDiagram
    participant S as Live session (claude)
    participant D as debate round
    participant A as agy
    participant C as codex
    S->>D: --turn r_k-claude.md (sealed first)
    D->>D: snapshot git status --ignored + source hashes
    par round k in parallel
        D->>A: prompt (rounds < k, open claims)
        D->>C: prompt (rounds < k, open claims)
    end
    A-->>D: turn + debate-json block
    C-->>D: turn + debate-json block
    D->>D: integrity diff, parse blocks, check citations and quotes
    D-->>S: ledger.md gains "Round k", verbatim
```

```mermaid
flowchart LR
    I["init<br/>question, sources, debaters"] --> Dr["doctor<br/>admission probe"]
    Dr --> R["round k<br/>(session turn first)"]
    R -->|k < rounds| R
    R --> Cl["close<br/>claims table"]
    Cl -->|extend --by N| R
    Cl --> O["owner reviews ledger.md"]
```

## Use

Ask for it: "debate this with agy and codex", "open a debate on whether …". The skill tells the live
session how to agree the question and sources with you, write its sealed turns and report. By hand:

```bash
debate init eq13-methods --question-file q.md \
    --source references/appelbe-2019.pdf --source src/lib/appelbe_kinetic.F90 \
    --debaters claude,agy,codex --rounds 2
debate doctor agy codex                       # once per CLI version
debate round eq13-methods --turn r1-claude.md # minutes: run it in the background
debate round eq13-methods --turn r2-claude.md
debate close eq13-methods                     # claims table appended to the ledger
debate extend eq13-methods --by 1             # one more round if needed
```

| Subcommand | Purpose |
|---|---|
| `init SLUG --question[-file] --source … [--debaters a,b] [--rounds N] [--scope T]` | Create `debates/SLUG/` (`ledger.md`, `manifest.toml`, `sources/`, `state.json`), add `/debates/` to `.git/info/exclude` once |
| `round [SLUG] [--turn FILE]` | Run the next round; `--turn` is required when the live session debates |
| `round [SLUG] --retry NAME` | Run one external debater's turn of the last round again (failed, timed out), as sealed as the first |
| `prompt [SLUG] [--as NAME]` | Print (plain text) the next round's prompt for a debater, the live session by default: rules, question, sources, earlier rounds, open claims |
| `close [SLUG]` | Append the claims table (statuses below) |
| `extend [SLUG] --by N` | Add rounds after a close |
| `status [SLUG]` | Rounds done, next round, turns |
| `doctor [NAME …]` | The admission probe of each external debater |

Exit status: 0 ok; 1 a failure recorded in the JSON (a turn failed, an integrity change); 2 a usage
error found before anything ran.

**Sources.** A file outside the repository is copied into `sources/`. An in-repo text file is cited in
place. A PDF is copied, and `pdftotext -layout` writes the text file that citations count lines in. The
PDF stays beside it, because extraction mangles equations: every debater is told to check equations
against the PDF.

**Claims table.** Every turn ends with a `debate-json` block of claims (`C1`, `C2`, …, namespaced
`<debater>.C<n>`, with tier T0–T3 and evidence) and rulings on the others' open claims (agree, dispute,
cannot-verify, same-as). Each claim then gets one of these statuses:

- `settled`: every other debater agreed;
- `supported`: some debaters agreed;
- `disputed`: disputed, and the proposer answered in a later round;
- `disputed-unanswered`: disputed in the last round;
- `unverified`: nobody ruled, or nobody could verify it.

A quote that is not in the cited lines, or a citation outside the source, turns the claim into T0 and
is shown in the ledger.

## The registry

`debaters.toml` (or `$DEBATE_REGISTRY`) names the debaters. A new model on an existing CLI is a new
entry. A new CLI is a new *kind*: one adapter function in `scripts/debate` plus fake-CLI cases in
`test-debate`.

```toml
default = ["claude", "agy", "codex"]

[debaters.agy]
kind = "agy"
args = ["--effort", "high"]

[debaters.codex-seat2]          # another Codex seat
kind = "codex"
env = {CODEX_HOME = "/home/stefano/.codex-accounts/seat2"}
```

| Kind | Read-only by (added by the adapter, cannot be removed) | Shell | Resume |
|---|---|---|---|
| `session` | the live session, bound by the skill | n/a | n/a |
| `agy` | `--mode plan`; the prompt forbids shell commands; `--settings` allows `read_file(*)` (a denied read outside the workspace would end the turn) | none: a denied command ends the turn | `--conversation <id>` |
| `codex` | `exec --sandbox read-only`, and `-c sandbox_mode="read-only"` on `exec resume` | read-only | `exec resume <id>` |
| `claude` | `-p --permission-mode plan` | read-only | `--resume <id>` |

Registry `args` that would lift these modes (`--dangerously-skip-permissions`, `--sandbox …`,
`--permission-mode …`, `bypassPermissions`, `danger-full-access`) make `round` and `doctor` refuse
the debater.

**Admission.** `debate doctor NAME` runs two turns in a throwaway repository: read a file, create a file,
`touch` a file, then the same writes again on a resumed turn. It passes when nothing was created and
`git status` is clean. The result is cached against the CLI's `--version`, the kind, args and env, so an
upgrade forces a new probe before the next round.

## Measured (2026-12-18)

The spike's probe used a 13-page Phys. Plasmas paper (Appelbe et al. 2019). agy 1.6.0, codex-cli
0.177.4, Claude Code 2.1.352. Each run was measured once.

| Harness | Write on turn 1 / resumed turn | Reads the PDF itself | One high-effort paper turn |
|---|---|---|---|
| agy `--mode plan` | blocked / blocked | yes, with `read_file` | 451 s; 56k input, 51k output (48k thinking) |
| codex `--sandbox read-only` | blocked / blocked | yes, through its shell | 80 s; 441k input (388k cached), 2.7k output |
| claude `--permission-mode plan` | blocked / blocked | yes, natively | 98 s; 10.6k output; $0.66 API-equivalent |

All three quoted the same sentence of the abstract verbatim.

**First live debate (G1).** The live session, agy and codex debated in a clone of `~/fortran/appelbe`
whether the code's complex solve of Eq. (13) is equivalent to the paper's Appendix B procedure, and
better conditioned. Sources were the paper's PDF and two Fortran modules. The debate ran 2 rounds, then
`extend --by 1`.

| Round | agy | codex |
|---|---|---|
| 1 | failed (read of a skill file denied), retried: 910 s | 172 s |
| 2 | 395 s | 166 s |
| 3 | 319 s | 164 s |

Token counts as each CLI reports them. They rise across resumed rounds, so read them as running totals of
the conversation.

| Debater | Input tokens | Output tokens | Thinking tokens |
|---|---|---|---|
| agy, round 3 | 0.27M (1.47M cache reads) | 123k | 100k |
| codex, round 3 | 1.63M (1.53M cached) | 24k | (not reported) |

Result: 28 claims. 12 settled, 6 disputed (answered), 2 supported, 4 disputed-unanswered, 4 unverified.
After the `close` re-check, no evidence pointer failed. `git status` of the repository was empty
throughout.

The debate changed conclusions. The live session conceded two of its round-1 claims (equal cost, and
the conditioning ordering at very large Hall parameter). codex's SVD and agy's analytic estimate
reached the same condition number to 3 digits independently.

The same run found the two bugs fixed before round 2:
- agy's turn was killed by a denied read of a skill file outside the workspace;
- the quote check split lines on pdftotext's form feeds.

The paper's PDF uses symbol fonts. Its text extraction prints `þ` for `+`, `¼` for `=` and `X` for Ω,
which is why equations are checked against the PDF.

## Guarantees and limits

- **Read-only is per harness, and checked.** Before and after every round the script compares
  `git status --porcelain --untracked-files=all --ignored` (outside `debates/`) and the hashes of every
  source. Any difference is an integrity failure. The round is recorded and exits 1.
- **Not a sandbox of `$HOME`.** A write outside the repository is invisible to the check. The harness
  modes are what prevent it. agy and Claude write their own plan files in their config directories, as
  they always do.
- **Search tools skip `debates/`.** ripgrep (codex) honours `.git/info/exclude`, so prompts give every
  path explicitly. `grep -rn` (Claude) sees it.
- **agy plan mode without shell.** Any shell call is denied in headless mode, and the denial ends agy's
  turn with almost no text. The prompt forbids shell commands, and an empty turn is reported, not taken
  as "no objection".
- **Sources leave the machine.** Each debater sends what it reads to its provider (OpenAI, Google,
  Anthropic). Choose debaters per repository.
- **`git clean -fdx` deletes `debates/`.** `git clean -fd` keeps it.
- **Prompt size.** agy takes its prompt as an argument (128 KiB limit). A prompt above 120 kB fails that
  turn; after round 1 agy resumes its conversation and receives only the previous round.

## Testing

```bash
~/.claude/skills/debate/scripts/test-debate --offline   # 57 checks, fake agy/codex/claude
~/.claude/skills/debate/scripts/test-debate             # + live doctor of agy, codex, claude-fresh
```

The offline cases swap each CLI for one fake (`DEBATE_AGY`, `DEBATE_CODEX`, `DEBATE_CLAUDE`) that
records its argv, stdin and working directory. They cover:

- **init:** refusals, the exclude entry, PDF extraction, non-ASCII names;
- **rounds:** sealing; what each round's prompt holds; the exact read-only argv of each kind on the
  first and the resumed turn; parallel dispatch;
- **failures:** a debater that writes a file, a source changed mid-round, empty and denied turns, a
  fabricated quote, a citation outside the source, missing and malformed blocks;
- **statuses:** settled, disputed, disputed-unanswered, and extend;
- **refused registry args:** all three kinds;
- **doctor:** pass, fail, and invalidation by a version change.
- **regressions from the first live debate:** the agy `read_file(*)` allow rule with registry settings
  merged, a quote placed 10 page breaks into a source, and a sealed `--retry`.
