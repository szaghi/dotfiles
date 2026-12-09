---
name: semantic-commit
description: Prepare a changelog-ready Conventional Commits message when the owner asks for a semantic commit or a message for staged or current-session changes. Return the message and changelog preview for the owner to commit.
---

# Semantic commit

Read the [shared semantic-commit command](workflow.md) for staging rules, type
selection, message format, issue footers and changelog output. The user's text
following the skill name supplies the extra instructions.

Claude expands the command's Git Context block at invocation. In Codex or
Antigravity, collect that context with read-only Git commands from the
repository root. Check the open-night marker and inspect the staged diff before
any staging. For an open, uncommitted night, follow night-protocol's morning
handoff before daytime git.

Use the existing staged selection exactly, including partial-file staging. With
an empty index, stage only unambiguous in-scope paths as the shared command
specifies. Ask if a file mixes unrelated edits. Honor a request for message-only
or no staging by inspecting the requested changes without writing the index.

Print the proposed message and changelog preview. The owner runs git commit.
