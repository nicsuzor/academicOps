---
title: Repository task completion
type: template
default: true
description: "Worker: task completion for this repository -- run relevant checks when executable code changed, commit and push with no internal IDs, and release with evidence."
tags: [finish, default, lifecycle]
---

# Repository task completion

Completes a work task in this repository. Review, pull request management, and merge run separately after handback.

## Completion

1. **Check**: where the change touches executable code, run `make test` and `make lint` and cite the output. Pure instruction, spec, and documentation changes owe no unit tests (run repo doc/format/reference checks if touched).
2. **Commit and push**: commit to the working branch with a concise message carrying zero internal knowledge-base, task, note, or session identifiers (this repository is public) and push to `origin`. Never leave work uncommitted or unpushed.
3. **Evidence**: tick each acceptance item only with durable evidence (pushed commit SHA and branch, check output, or recorded artifact). Leave unmet items unticked with the limit stated.
4. **Release**:
   - `done` when all in-scope acceptance items are met.
   - `partial` when own in-scope items remain.
   - `failed` when checks fail or criteria cannot be met.
   - Never release as `review`.
