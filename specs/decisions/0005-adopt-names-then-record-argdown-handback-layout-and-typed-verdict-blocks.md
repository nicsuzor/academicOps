---
status: "accepted"
date: 2026-11-30
decision-makers: ["user"]
---

# Adopt Names-Then-Record Argdown Handback Layout and Typed Verdict Blocks

## Context

Inline-citation Argdown handbacks were too dense to scan and unparseable by `@argdown/cli`, while free-prose verdict reasons obscured which claims were accepted, hedged, or rejected. Maintaining two separate dialects between `argdown-toulmin` and `premise-check` also forced authors to learn conflicting house styles.

## Decision

Define one unified Argdown grammar in [`argdown-toulmin`](../../plugins/ida/skills/argdown-toulmin/SKILL.md) using names-then-record layout (`Ask:` and main conclusion first, claim-name blocks with inference bars, full claims and named evidence indented in the record beneath), and record verdicts as short separate blocks of typed objections (`->` / `_>` with `#defeats` or `#weakens`) plus `#accepted` claim names.

- Inter-agent handbacks use the same grammar at `shallow` depth (omitting `===` frontmatter, `{metadata}`, and CLI checks); [`premise-check`](../../plugins/ida/skills/premise-check/SKILL.md) retains only the hearsay rule, review procedure, and verdict recording.
- Bare locators ride inline inside claim sentences (`(@[file]:10-20)`) rather than spawning separate nodes.

Rejected: inline-citation blocks, footnote lists, checker-rewritten unified handbacks (obscures authorship), and maintaining two separate Argdown dialects.

## What would show it wrong

Reviewers or humans still cannot scan conclusions and claim dispositions quickly, or typed objections fail to produce clearer fixes than untyped prose reasons.

## History

- 2026-11-30: Adopted names-then-record handback layout and typed verdict blocks, then unified both dialects into `argdown-toulmin`.
