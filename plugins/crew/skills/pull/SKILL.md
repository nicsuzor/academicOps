---
name: pull
description: Claim a PKB task, do the job it specifies to completion, then /dump. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, do the job it specifies, then `/dump`.

## Claim and Assemble

- Look up and claim the task per `pkb://instructions` and `pkb://guides/task-graph`; if untracked personal/domain work, place it on the graph first. Name the session after the task summary.
- **Software-repository fence**: The PKB holds only the user's personal and domain work, notes, and plans. For software-development repositories, never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry): track tasks, bugs, roadmaps, and deferred ideas in GitHub Issues (and PR threads/reviews), durable architectural decisions in `docs/decisions/` (MADR), living contracts in `specs/`, cross-harness rules in concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`), and ephemeral plans/scratchpads in native harness local/session state (never `~/.claude/projects/*/memory/`).
- Treat `## Goal` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or template-backed `## Appendix: Sources` is missing (and the task is not `invoke /<skill>`), delegate composition to `bayard` on the `fast` tier; never self-compose. Follow those steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service; halt and report instead.
- Run only checks the task or repository calls for. Queue a follow-up in the PKB for personal/domain work, or in GitHub Issues for software-development repositories, when work needs another repository, external wait, or separate session.

Then `/dump`.
