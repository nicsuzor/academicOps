---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
decisions: [ADR-0001, ADR-0005, ADR-0009, ADR-0011, ADR-0017, ADR-0023, ADR-0024, ADR-0027, ADR-0031]
tags: [enforcement, verification, evidence-contract, hearsay, hooks]
---

# Evidence Contract and Claim Checks

Claim checks verify an argument on its face without parsing prose format: whether the conclusion follows, whether each claim attributes its source honestly, and whether any supplied rule is broken ([`hearsay`](../../plugins/ida/skills/hearsay/SKILL.md); Argdown notation in [`argdown-toulmin`](../../plugins/ida/skills/argdown-toulmin/SKILL.md) and [argdown.md](argdown.md)). Wire parameters, response semantics, and handle resolution belong to the claim checker's own specification and MCP instructions resource rather than being restated here.

## Cross-surface invariants

- **Hearsay rule:** first-hand testimony stands; relays name their source; tools do not testify, so the agent running a tool ends the chain (including channel send acknowledgements); accepted findings are not reopened.
- **Defective reports & tool hygiene:** defined in [`plugins/ida/CORE.md`](../../plugins/ida/CORE.md) (send back defective reports; assume tools work unless a tool actually fails, reporting verbatim errors).
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repository or configured knowledge base (never `/tmp/` or unpushed worktrees); diagnoses rest on runtime artifacts (traces, diffs, reproduced runs) rather than agent self-explanations.

## Claim checks by surface

- **Additive Serious persona ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md), [ADR 0017](../decisions/0017-two-ida-receipt-checking-chain.md)):** across Claude Code, `agy`, and OpenClaw, both Ida and her twin run `hearsay_verify_claims` (MCP) verbatim on every incoming agent message (**accept**, **reject** naming the defect, or **fix an obvious uncontroversial error and re-check**; stop with verbatim defects if non-converging; verify by reading and mark unchecked with the verbatim error on outage). Twin opens **Argument** with what was asked and returns **Argument** only; face Ida receipt-checks it, drafts **Summary** under [`rewrite`](../../plugins/ida/skills/rewrite/SKILL.md) ([ADR 0024](../decisions/0024-restore-self-contained-replies-in-ida-rewrite.md)) citing Step 2's clean `hearsay-<8hex>` handle, and runs a non-author summary check before delivery -- passing **only `Summary`** to 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` on console (refreshing Step 2 once on TTL expiry and retaining both handles; aligned across [`nope`](../../plugins/ida/skills/nope/SKILL.md) and `"Who you are"`), or handing `Summary` tool calls + ask + supporting `Argument` or sources to [`telegram-ida`](../../plugins/ida-telegram/agents/telegram-ida.md) on Telegram (which verifies claims via `ida:hearsay`, accommodations via `ida:rewrite`, and `<details>` folds before sending).
- **Root-only outbound hooks (`plugins/ida/hooks/hearsay_gate.py`, [ADR 0027](../decisions/0027-ida-hooks-outbound-claim-check.md)):** on Claude Code and `agy` (zero hooks on OpenClaw), when `HEARSAY_URL` is set, session-wide `PreToolUse` on known prose-bearing send tools and root `Stop` call `POST ${HEARSAY_URL}/adjudicate` (attaching `CF-Access-Client-Id`/`CF-Access-Client-Secret` strictly when both `CF_ACCESS_CLIENT_*` env vars are set; 1 refusal/block cap per turn). Root `Stop` skips subagents, async handoff waits, succeeded gated send tools, and turns ending on a clean 4-lens `verify_claims` with no subsequent tool call.
- **Base-layer and non-plugin interactive sessions:** sessions without `plugins/ida/agents/ida.md` call `verify_claims(claims=...)` directly on outgoing replies ([`SURFACE-INIT.md`](../../SURFACE-INIT.md)).
- **Startup & `agy` wake hygiene:** `SessionStart` injects [`plugins/ida/CORE.md`](../../plugins/ida/CORE.md) on interactive Ida, `crew`, and unnamed sessions ([startup-core-routing.md](../agents/startup-core-routing.md)); `_extract_agy_turn_prompt` (`plugins/ida/hooks/hydrate.py`) halts backward transcript scans at prior-turn execution steps so lagged timer wakes never replay earlier prompts.
- **Container and reconciliation boundary:** worker containers receive PKB access only when granted by the launcher profile ([polecat-system.md](../polecat/polecat-system.md)); software work lives in the owning repo's issue tracker and personal/academic/audit work in the PKB ([task-contract.md](task-contract.md); [ADR 0009](../decisions/0009-reverse-reify-and-reviewed-task-plans.md)). Asynchronous reconciliation checks formal acceptance compliance from the record alone, separate from any external container-exit check.
