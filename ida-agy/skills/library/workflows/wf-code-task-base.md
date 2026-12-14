---
id: wf-code-task-base
title: Repository change
type: template
alias: [wf-repo-change, wf-doc-base, wf-quick-fix]
description: "Worker: change files in one repository -- code, docs, instructions or config -- run the checks the repository already has, and place output where the composed workflow and task specify."
tags: [wf-template, base, task, code, docs]
---

## What this step does

Makes a change in one repository and commits it on the working branch, pushing to GitHub whenever running in a disposable polecat container or when the composed workflow and task specify; review, sign-off, approval, or delivery steps run only when the composed workflow includes them.

## Procedure

1. Read target files and the repository's conventions, doc-placement, and naming rules in full before editing.
2. Make the smallest change that meets the acceptance criteria:
   - Delete deprecated files rather than keeping parallel versions or dead history, and update affected READMEs, indexes, catalogs, or TOCs semantically in the same change (without adding mirror-check or generator scripts).
   - Prefer native platform, client, format, and build mechanisms over custom wrappers or bespoke orchestration, and never write shell `while`, `until`, or `sleep` polling loops (use background dispatch and native notifications).
3. Run the checks the repository already uses (its tests, linters, build) on what you changed. Add or update a test only when the repository keeps a test suite and the change is to code that executes; never for docs, instruction text or config, and never in a repository without tests or whose instructions forbid them.
4. Commit to the working branch with a short message saying what changed and why (no private task, session, or knowledge-base identifiers). In a disposable polecat container -- where nothing local persists on exit and interactive-container `scratch` folders are inaccessible -- push the working branch to GitHub where repository push is authorized (or follow the composed workflow's output contract).

## Output contract

Committed changes pushed to GitHub when running in a disposable container or where the composed workflow and task specify (never left only in a disposable container or interactive `scratch` folder), plus a report giving the check results (or that the repository has none) against each acceptance item.

## When to include

Any task whose output is a change to files in a repository.
