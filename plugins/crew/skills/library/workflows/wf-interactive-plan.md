---
id: wf-interactive-plan
title: Interactive planning and coordination
type: template
alias: [wf-interactive-work]
description: "Crew: lightweight in-session scoping, option comparison, or non-repo coordination directly with the user."
tags: [wf-template, interactive, crew, planning]
---

Handles lightweight scoping or coordination in-session without unsupervised task ceremony.

1. Ground the problem in primary sources and agreed decisions.
2. Present real trade-offs with a clear recommendation, or complete the bounded in-session coordination step.

## Boundary

Any implementation, repository change, or work requiring independent review belongs outside in-session execution. The PKB holds only the user's personal and domain work, notes, and plans: route personal/domain execution to a polecat task, and for software-development repositories never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry). Track software tasks, bugs, roadmaps, and deferred ideas in GitHub Issues (and PR threads/reviews), durable architectural decisions in `docs/decisions/` (MADR), living contracts in `specs/`, cross-harness rules in concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`), and ephemeral plans/scratchpads in native harness local/session state (never `~/.claude/projects/*/memory/`).

## Output contract

Concise recommendation or completed coordination outcome returned in-session.

## When to include

In-session scoping, quick option comparisons, or lightweight non-repo coordination with the user.
