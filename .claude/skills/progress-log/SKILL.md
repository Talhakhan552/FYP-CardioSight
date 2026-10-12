---
name: progress-log
description: Add a dated entry to docs/PROGRESS.md summarising recent work, for advisor meetings.
disable-model-invocation: true
allowed-tools: Bash(git log *) Bash(git status *)
---

## Recent commits

!`git log --since="14 days ago" --pretty=format:"%h %ad %an %s" --date=short`

## Uncommitted changes

!`git status --short`

## Instructions

Add a new entry at the top of the "Log" section in `docs/PROGRESS.md`, dated today, with:

- Done: what was completed, grouped by package, in plain language an advisor can follow.
- In progress: work started but not finished.
- Blocked or needs a decision: anything waiting on the advisor or the team, with the matching
  Open item number from `docs/DECISIONS.md` if there is one.
- Next: the next one or two tasks per member.

Use only what the commits, the working tree and this conversation show; do not invent progress.
Keep the entry under 25 lines. Update the "Next tasks" table if it changed.
