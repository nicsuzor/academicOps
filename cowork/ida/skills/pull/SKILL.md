---
name: pull
description: Claim a knowledge-base task, do the job it specifies to completion, then run session exit and handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a knowledge-base task, do the job it specifies, then run session exit and handover.

## Claim and Assemble

- Look up and claim the task per the configured knowledge-base server's canonical instructions and task-graph guide; if untracked, place it on the graph first with `/q`.
- Treat `## Ask` and `## Goal` as fixed, and `## Acceptance` as fixed except ticking boxes. If `## Instructions` or `## Appendix: Sources` is missing, execute directly when the task is a single lookup, a specific directed action, or `invoke /<skill>`; otherwise run `/reify` to compose the steps onto the task first. Follow any composed steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- For repository tasks, commit and push incrementally to the working branch on an authorized remote (no private or identifying data on public surfaces, and explicit user approval before external remotes outside the user's orgs and designated repos per `data-boundaries`); open a PR when `## Output`, the composed workflow, or the repository's landing route calls for one.
- **Costly or irreversible runs**: Before starting a run that costs real money or cannot be undone, or making the files it works from (manufacturing outputs and orders, large batch model runs), carry out the pre-flight fact check from the workflow store and save its audit table in the run's project. This includes a run the user directed or called urgent.
- **Walkthrough and pre-direction hold**: Under `exercise-authority` Exception 4 (user-directed holds or choices reserved to the user), when the user asks for a walkthrough or exploration before selecting a direction, stop before implementation and set `RequestFeedback: false` on exploratory artifacts. Treat approval of an exploratory document as authorizing only the named action, leaving unapproved implementation halted until the user directs it.
- If a task requires another host or service outside the current environment, halt and report.
- Run only checks the task or repository calls for. Queue an actionable follow-up task for work needing another repository or separate session (noting any outside hold as a fact in the task body rather than queueing a wait task).

Then run session exit and handover (`/dump`).
