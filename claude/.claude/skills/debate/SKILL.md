---
name: debate
description: Hold a multi-party, read-only research debate between the live Claude session and other agents (agy, codex, a headless Claude, more from a registry) in the repository under study, with shared sources, simultaneous rounds and a verbatim ledger the owner reviews. Use when the owner wants ideas debated rather than one model's view, e.g. "debate this with agy and codex", "let agy challenge the plan", "brainstorm this with the others", "open a debate on <question>". Not for implementation (the owner implements after reviewing) and not for mechanical tasks (that is delegate).
---

# Debate

`DB=~/.claude/skills/debate/scripts/debate` (also `debate` on the owner's PATH). Every subcommand
prints one JSON object; exit 0 ok, 1 a recorded failure, 2 a usage error before anything ran.
Full reference: `docs/claude/debate.md` in the dotfiles.

You are one debater **and** the one who runs the script. The script keeps you honest: it takes your
turn before the other debaters write theirs, appends every turn verbatim, and checks every citation.
Your duties below keep the rest honest.

## When

A research question where independent readings of the same sources are worth more than one fluent
answer: a method choice, the interpretation of a paper, a design fork in a scientific code. Not for a
question a command can settle, and never for writing code.

## Open

```bash
$DB init <slug> --question-file q.md --source paper.pdf --source src/scheme.F90 \
    [--debaters claude,agy,codex] [--rounds 2] [--scope "..."]
```

- Run it at the root (or inside) the repository under study. The ledger goes in `debates/<slug>/`,
  excluded from git through `.git/info/exclude`.
- **Agree the question, scope, sources and debaters with the owner before `init`.** The question is
  the owner's, not your framing of it.
- Sources outside the repository are copied, PDFs get a `pdftotext -layout` extraction, in-repo text
  files are cited in place. Citations are `S<n>:L<a>-L<b>` on the text file.
- Debaters: `claude` is you (the live session, kind `session`). `claude-fresh` is an independent
  headless Claude without this conversation. List the others with `cat ~/.claude/skills/debate/debaters.toml`.
- Each external debater needs a passing admission probe for its current CLI version:
  `$DB doctor agy codex`. It proves the debater cannot write (turn 1 and a resumed turn) and is cached
  until the CLI version, its registry entry or the `debate` script itself changes (the cache is keyed
  on the script's sha256, so a `git pull` that touches it asks for a new probe). `round` refuses a
  debater without one.

## Each round

1. **Write your turn first, before reading anything of this round.** `$DB prompt <slug>` prints the
   rules, the question, the sources, the earlier rounds and the claims you must rule on. It is what the
   other debaters receive, built from rounds < k only, so reading it keeps the round sealed. Argue in
   prose; cite `S<n>:L<a>-L<b>` with quotes copied exactly; rule on every open claim of the others
   (agree, dispute, cannot-verify, same-as); end with exactly one ```debate-json``` block.
2. Run the round in the background (turns take minutes):
   `$DB round <slug> --turn r<k>-claude.md` with `run_in_background`.
3. When it returns, read the round in `ledger.md` (or `rounds/r<k>/*.md`), including the **Checks**
   lines: a failed quote or citation turned that claim into T0.
4. `status: failed` means a debater's turn failed (timeout, empty response, denied actions) or the
   integrity check found a change in the workspace or the sources. The turns are kept. Report it; an
   integrity failure ends the debate until the owner has looked.

## Your obligations as a debater

- **Seal before reading.** Never read another debater's round-k text before your round-k turn is
  submitted. The script makes this structural for the round's own turns; do not defeat it by asking a
  debater outside the script.
- **Pointers, not paraphrase.** Never replace a source with your summary of it. Cite lines and let the
  others read them.
- **Disagree on the merits.** Concede a point only when the evidence moves you, and say which evidence.
  Do not settle to reach consensus: an open dispute is a result.
- **Others' claims are T0 to you** until you have checked their evidence yourself
  (`ai-research-verification`). Equations extracted from PDFs can be mangled: check a claim that rests
  on an equation against the PDF.

## Close and report

```bash
$DB close <slug>            # appends the claims table to the ledger
$DB extend <slug> --by 1    # one more round after reading the result, then round + close again
```

With the default 2 rounds, objections raised in round 2 end as `disputed-unanswered`. Statuses:
- `settled`: every other debater agreed.
- `supported`: some debaters agreed.
- `disputed`: answered by the proposer in a later round.
- `disputed-unanswered`
- `unverified`

**Report to the owner with the ledger path and the claims table counts.** Do not summarize the other
debaters in your own words in place of the ledger: the owner reads their turns verbatim. You may say
where you still disagree and why, as yourself.

## Limits

- Read-only is enforced per harness: agy plan mode (no shell at all), codex's read-only sandbox,
  Claude plan mode, plus the script's before/after check of `git status --ignored` and source hashes.
  Writes outside the repository (in `$HOME`) are not detected by the script.
- Sources go to each debater's provider (OpenAI, Google, Anthropic).
- `git clean -fdx` deletes `debates/`; `git clean -fd` keeps it.
