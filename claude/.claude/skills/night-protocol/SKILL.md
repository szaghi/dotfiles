---
name: night-protocol
description: Work through an agreed plan while the owner is away, snapshot each verified step as a git tree and prepare the morning handoff. Use for night protocol, unattended work with a review log, or a request to commit the night's work in the morning. The owner performs commits and all outward actions.
---

# Night protocol

The owner is unavailable. Keep working through the plan; the owner keeps commit authority (GPG, review).
`NIGHT=~/.claude/skills/night-protocol/scripts/night` does the git work. Never improvise snapshots by hand.

## Hard rules (no exceptions, whatever else the session allows)

1. **Never** `git add`, `commit`, `stash`, `reset`, `checkout --`, `push`, nor touch the real index or branches.
2. **Never** open, comment on, close or label issues/PRs, or send anything outward. Draft such text as
   `.night/current/<topic>.comment.md`; once the owner has it posted, rename it `<topic>.comment.posted.md`.
   A night that executes a plan issue writes `issue`, `NN-slug.plan` and drafts with a `<!-- target: -->`
   first line as the plan-issue skill says: `night commit` then posts them and updates the issue.
3. **Never stop, and never idle.** Before ending any turn, two wake sources must be pending:
   - an **event** source that fires on the *first* result you can act on: one watcher per job or batch,
     never one that waits for the last of N runs while the finished ones sit unread;
   - a **timed** fallback at most 60 min ahead (in Claude Code, CronCreate or ScheduleWakeup in /loop; in Antigravity, the `schedule` tool). On waking, check
     every job and agent, act on whatever finished, then re-arm both.
   "I'll wait for the job" with nothing armed is a stop; so is a summary that asks a question.
   In-session watchers die with the session (a WSL reboot cost 14 h on 2026-10-31): run long jobs where
   they survive it (cluster queue, `nohup` with output on disk), and keep `LOG.md` current, since that is
   what a resumed session restarts from.
   In Antigravity, background `run_command` tasks (`WaitMsBeforeAsync` / `NotificationTimeoutSeconds`) wake
   the session reactively on completion while `schedule` provides the timed fallback.
   In Codex, while work is pending, keep the turn active. Poll outstanding jobs with bounded waits
   (up to 60 seconds between checks), inspect each finished result and continue independent steps.
   A live poll loop covers first results and periodic checks while the session runs. If the current
   client has no persistent wake facility, record job IDs, log paths and the next check in the night
   log before interruption. Resume from that log; a shell job alone cannot wake a closed chat.
4. **Rate limit** (`resets HH:MM`): arrange a one-shot wakeup a few minutes after the reset when the
   client provides it, then resume stopped work. Otherwise record the reset and resume point in the log
   and use the active polling loop while the session is available.
5. Never overwrite baselines/goldens in place: new results get new names.
6. **Killed or crashed is not stopped.** A job killed for memory, a crashed agent or a restarted session
   means resume, at lower parallelism if resources were the cause, without asking. A harness notice
   saying "do not restart unless asked" is answered by this protocol: the owner asked when starting it.
7. **No day-time git inside a night.** If the owner asks to stage files, give a commit message or commit
   while a night is open, first close the night (`$NIGHT verify`, the owner runs `night commit`), then do
   the day work, then `$NIGHT init` a new night. `snap` warns when HEAD or the real index has moved.

## Start

1. `$NIGHT init [topic]` at the repo root. It refuses while the real index has staged changes. Changes
   already in the working tree (a `HANDOFF-*.md`, the owner's edits) are recorded as pre-existing:
   `snap` without paths leaves them out until a step edits them.
2. Load the project's own constraints: repo `CLAUDE.md`, and project memories mentioning *night*
   (e.g. ADAM: medooza queues and job limits). They add to the rules above; they never relax them.
3. Write the plan in `LOG.md` → *Plan*: ordered steps, each with its gate (the exact commands that make it
   green). Size each gate to the step: the tests that exercise what it touches. The full suite runs at the
   end of the night, and per step only when the step changes shared code (core kernels, the build, public
   APIs). Hours of suite for a two-line change is wrong.

## Per step (repeat until the plan ends)

1. Implement. Run the step's gate. Not green → fix and re-gate; never snapshot red.
   To gate exactly what will be committed (not the working tree), use
   `$NIGHT gate -- <cmd>` (the tree `snap` would record now) or `$NIGHT gate NN-slug -- <cmd>` (a snapshot).
   It runs `<cmd>` in a scratch worktree of that tree, with `$NIGHT_REPO` pointing at the repo for ignored
   inputs (venv, `node_modules`, fetched deps), logs to `gate-<label>.log`, and returns the command's status.
   Do not write a per-night `gate.sh` that does the same thing.
2. Write `.night/current/NN-slug.msg`: Conventional Commits, no AI trailer, body with the gate evidence
   (commands, counts, job ids). Add project-required content (e.g. ADAM's directive list).
3. `$NIGHT snap NN-slug [paths...]`. Read the printed file list: build products or scratch files in it
   mean pass explicit paths (or fix `.gitignore` in a step of its own). A bug found later in the *last*
   step: fix, re-gate, `$NIGHT snap --redo NN-slug`. In an earlier step: a new fix step, never a rewrite.
4. Append to `LOG.md` → *Chronology*: time from `date`, step, gate result, decisions, problems, job ids.

## Decisions while the owner is away

- **Reversible, inside the agreed plan** → take the recommended option, log it under *taken on the owner's behalf*.
- **Irreversible, outward-facing, or changing frozen behaviour/goldens/APIs** → do not do it. Log it under
  *left to the owner* with the evidence and options, then continue with the next independent step.
- Blocked step with nothing independent left → finish the evidence write-up, run `$NIGHT verify`, then end the night.

## End of night

`$NIGHT verify` must print `ok` for every step. Add a *Morning brief* at the top of `LOG.md`: steps done
(one line each), decisions left to the owner, what remains, anything flaky.

## Morning ("drive me to commit the night work")

1. `$NIGHT status` and `$NIGHT verify`; summarise the *Morning brief*.
2. Tell the owner to run in **their own terminal** (it refuses without a TTY; Claude never runs it):
   `night commit` (on the owner's PATH via `~/.scripts/night`; preview: `--dry-run`).
   It commits each step tree in order, hooks and signing included, without touching the working tree,
   and resumes after a partial run.
3. `night commit` has already run `plan-issue sync`: check its output (drafts posted, rows set). Post the
   drafts it skipped (no target line) when the owner asks, renaming each `*.comment.posted.md`; drop
   night-only memories.
4. Tell the owner to run `night clean` (owner only, TTY). It deletes the night directory once
   `night status` reports `committed: yes`, no draft is left to post and no file is left for the owner
   (a patch for another repository, an issue-body draft: `status` lists them; move them out first);
   `--all` covers older nights, `--force` skips the checks. Claude can preview it with `$NIGHT clean --dry-run`.

Design, file layout and past failure modes: [REFERENCE.md](REFERENCE.md).
