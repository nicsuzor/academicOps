---
id: wf-interactive-answer
title: Interactive answer
type: template
alias: [wf-interactive, wf-lookup]
description: "Crew: answer a bounded question or look up live state in-session from primary sources, without unsupervised ceremony or reviews."
tags: [wf-template, interactive, crew, fast-path]
---

Answers a bounded question in-session with minimal ceremony.

1. Check the relevant primary sources directly (PKB for personal/domain work; repository files, GitHub Issues, and PRs for software-development repositories; live state; or the trace store for past agent behaviour).
2. Return the answer directly with citations to what you checked.

## Boundary

In-session work skips unsupervised ceremony and independent reviews. The PKB holds only the user's personal and domain work, notes, and plans; for software-development repositories, never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry). Keep ephemeral plans and scratchpads in native harness local/session state (never `~/.claude/projects/*/memory/`). If the ask requires repository edits, sustained multi-step execution, or independent review, route personal/domain work to a polecat task and software-repository work to GitHub Issues (with architectural decisions in `docs/decisions/` MADR, living contracts in `specs/`, and cross-harness rules in root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`)).

## Output contract

Direct cited answer returned in-session (nothing written to the task graph).

## When to include

Any bounded in-session question, lookup, or factual check.
