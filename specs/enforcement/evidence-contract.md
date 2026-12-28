---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
tags: [enforcement, verification, evidence-contract, hearsay, hooks]
---

# Evidence Contract and Claim Checks

What counts as established between agents, and where claims are checked on each surface.

A claim check looks at the face of what was sent: whether the conclusion follows, whether each claim says where it comes from, and whether a supplied rule is broken. It never parses format and does not decide how much proof is enough. A clean result is established for whoever receives it (`explanations-not-reasons`). The procedure is in the [`hearsay`](../../plugins/crew/skills/hearsay/SKILL.md) skill. The tool's parameters and responses belong to the claim checker's own specification and served instructions.

## Evidence between agents

- **Hearsay rule:** first-hand testimony stands. A relay names its source. Tools do not testify, so the agent that ran a tool ends the chain. Accepted findings are not reopened.
- **Defective reports go back to their author:** defined in [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md), with the rules for handbacks.
- **Briefs are checked on receipt:** defined in [`do-one-thing`](../../plugins/crew/rules/none/do-one-thing.md), so it holds on every surface that loads the axioms. The workflow composer sets caller-added process detail aside instead ([ADR 0016](../decisions/0016-composition-uses-the-brief-only-to-select-workflows.md)).
- **Evidence is durable:** evaluation artifacts and findings persist in the repository or the configured knowledge base, never only in a temporary directory or an unpushed worktree.
- **Costly runs get their facts checked at the source:** the claim check reads an argument on its face, so it cannot catch a figure whose named source does not say it (no objection in three of three live checks). The owner directed on 2026-12-28: "as part of the checks before expensive runs (including generating outputs for manufacturing etc as well as big batch llm runs or whatever), we do a proper check of all important facts with an audit table in the project." The [pre-flight workflow](../../plugins/crew/skills/library/workflows/wf-preflight.md) carries it.
- **Causes rest on runtime evidence:** an agent's account of why it acted is never a root cause. Diagnoses rest on traces, diffs, and reproduced runs.

## Claim checks by surface

- **Sessions with the `ida` plugin** (Claude Code, `agy`, OpenClaw): two Idas check on receipt, by instruction and with no hooks. The chain is defined in [`ida.md`](../../plugins/ida/agents/ida.md) and its reasons in [ADR 0017](../decisions/0017-two-ida-receipt-checking-chain.md). How replies read is defined in [`rewrite`](../../plugins/ida/skills/rewrite/SKILL.md), and redoing a rejected answer in [`nope`](../../plugins/ida/skills/nope/SKILL.md).
- **Interactive sessions without `ida`:** the agent that speaks with the user runs `verify_claims` on its own reply before sending it.
- **Telegram:** `ida-telegram:telegram-ida` is the only agent that calls Telegram tools. It checks send authorization, that the draft came through the checked chain, formatting and routing, and collapsed folds, then sends the draft unchanged or returns its defects.
- **Outbound enforcement (optional):** the [`ida-hooks`](../../plugins/ida-hooks/README.md) plugin posts outbound prose to the claim-checking service at `HEARSAY_URL`, which has no default. OpenClaw gets no hooks.
- **Containers and reconciliation:** a container hands back through its task or its final output ([polecat system](../polecat/polecat-system.md)). Reconciliation then checks finished work against its criteria from the record alone ([work-unit contract](task-contract.md)). A worker dispatcher may also run its own claim check when a container exits; that belongs to its own instructions.
