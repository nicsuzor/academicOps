---
id: wf-code-task-base
title: Repository change
type: template
alias: [wf-repo-change, wf-doc-base, wf-quick-fix]
description: "Worker: change files in one repository -- code, docs, instructions or config -- run the checks the repository already has, and place output where the composed workflow and task specify."
tags: [wf-template, base, task, code, docs]
---

## Procedure

1. Read target files and repository rules/conventions in full before editing.
2. Make the smallest change meeting acceptance: delete deprecated files instead of keeping dead parallels, update affected indexes/READMEs in the same change, prefer native mechanisms over wrappers, and avoid polling loops (`while`, `until`, `sleep`).
3. Run existing checks (tests, linters, build) on what you changed.
4. Commit on the working branch with what changed and why (no private task/session/KB IDs). Push in disposable containers or when the composed workflow directs.

## Output contract

Committed (and pushed, when required) changes with check results mapped to each acceptance item.

## When to include

Any task changing files in a repository.
