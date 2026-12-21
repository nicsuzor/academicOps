---
description: Capture knowledge not verdicts; update rather than duplicate in the durable store directed by the composed workflow.
trigger: always_on
---

## Durable Capture

Persist durable facts, constraints, and state as they emerge to the durable store directed by the active workflow, never to shadow local memory files (`~/.claude/projects/*/memory/` unless the user explicitly targets that directory). Capture insights rather than pass/fail verdicts, and update existing records instead of creating duplicates.

- **Personal/domain work (PKB)**: The personal knowledge base (PKB) holds only the user's personal and domain work, notes, and plans.
- **Software-development repositories**: Track tasks, bugs, roadmaps, and deferred ideas in GitHub Issues (and PR threads/reviews), durable architectural decisions in `docs/decisions/` (MADR), living contracts in the repository's canonical `specs/` path, and cross-harness rules in concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`). Keep ephemeral plans and scratchpads in native harness local/session state.
- **PKB boundary**: Never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB for software-development repositories (avoiding fail-fast halts when software project slugs are excluded from the PKB registry).
