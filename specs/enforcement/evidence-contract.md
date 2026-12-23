---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
decisions: [ADR-0001, ADR-0005, ADR-0006, ADR-0009, ADR-0011]
tags: [enforcement, verification, evidence-contract, hearsay, hooks]
---

# Evidence Contract and Claim Checks

On Claude Code and Antigravity (`agy`), Ida's twin checks its answer with `verify_claims(claims=...)` before handing it back, and face Ida owns the executive summary and checks it with `verify_claims(claims=...)` before delivery; a handback missing both a check handle and a standing label is sent back, and no answer is re-checked on receipt. The check is on the face of what was sent and never parses format. It asks whether the conclusion follows and answers the ask, whether each claim says where it comes from, and whether a supplied rule is broken. It does not decide how much proof is enough: a passed result is established for whoever receives it (`explanations-not-reasons`). The procedure is the [`hearsay`](../../plugins/crew/skills/hearsay/SKILL.md) skill, which the `hearsay` server's checkers also load, and the Argdown form is in [`argdown-toulmin`](../../plugins/crew/skills/argdown-toulmin/SKILL.md); this spec places the checks on each surface.

## Cross-surface evidence contract

- **Hearsay rule:** first-hand testimony stands; relays name their source; tools do not testify, so the agent that ran a tool ends the chain; accepted findings are not reopened.
- **Send back, never re-verify:** defined in [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md) (alongside handback conclusion-and-justification rules).
- **Short briefs:** a dispatching agent carries a short summary of the user's request and authority boundary, and trusts subagents and workers to do their job.
- **Briefs checked on receipt:** a receiving agent checks every incoming brief before acting and sends back any brief unfaithful to its ask, standing mandate, or governing workflow or conflicting with the axioms, never one that merely paraphrases, supplies context or pointers, or leaves out split parts of the ask; defined once in the [`do-one-thing`](../../plugins/crew/rules/soft_deny/do-one-thing.md) axiom, so it holds on every surface with or without the `ida` plugin, while the `verify_claims` checks below stay the `ida` plugin's.
- **Telegram sender:** on Telegram, only `ida-telegram:telegram-ida` calls Telegram tools, sending the user-facing agent's draft unchanged or returning its defects.
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repo or PKB (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).

## Claim checks at the sender

The claim-checking service's base URL comes from the `HEARSAY_URL` environment variable, with no default.

- **`ida` plugin (`Claude Code` and `agy`, [`ida.md`](../../plugins/ida/agents/ida.md)):** no hooks. Ida's twin calls the MCP tool `verify_claims(claims=...)` (no `ask` parameter) with its full cited answer and returns plain prose with the `hearsay-<8hex>` handle (fixing `<gaps>` or Stage 2 objections, or severing clean claims and labelling unchecked parts with their standing). Face Ida sends back a handback missing both a check handle and a standing label; otherwise she loads `/rewrite`, drafts the executive summary, and calls `verify_claims(claims=...)` before delivering. This is an instruction: nothing mechanical enforces it.
- **Telegram `send_rich_message` ([`channel-core.ts`](../../plugins/ida-telegram/src/core/channel-core.ts)):** before the message is sent, the server posts `{ask, claims}` to `${HEARSAY_URL}/adjudicate` (using the service's `[routes.adjudicate]` provider default), where `claims` is the draft text (including collapsed `<details>` sections) and `ask` resolves in order: (1) if `proactive: true`, the required `ask` naming the authorizing standing instruction, framed as `Proactive message (no inbound ask; standing instruction): <ask>` (missing or whitespace-only `ask` fails closed without calling Telegram or `/adjudicate`); (2) the full persisted inbound prompt recorded for `(chat_id, reply_to)` when set and found; (3) the caller's explicit non-empty `ask`; (4) the latest full inbound prompt recorded for the target thread, falling back to latest for the chat (system-only notices do not overwrite recorded prompts). Only `PASS` sends; `REVISE` or `FAIL` returns the service's reply to the agent unsent; an HTTP error, timeout, or reply with no verdict fails the tool call and nothing is sent.
- **MCP `verify_claims`:** on clients without the `ida` plugin (OpenClaw), the user-facing agent calls `verify_claims(claims=...)` before replying.
- **Startup:** `SessionStart` injects `plugins/crew/CORE.md` on interactive Ida and `crew`-role sessions (omitted for non-Ida agents and polecat workers per [startup core routing](../agents/startup-core-routing.md)).
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's prompt.
- **Claim-checker caller contract:** wire parameters, response semantics, and caller obligations are owned by the claim checker's own specification ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`) rather than restated here.
- **Container and reconciliation boundary:** isolated polecat workers have no PKB access and hand back via their final output, held in polecat's run and event store. Whole-framework auditing is the owner's own knowledge-base work, software work completes in its owning repository's GitHub issue, and GitHub issues are the audit's output once the solution is determined ([the work-unit contract](task-contract.md); [ADR 0009](../decisions/0009-reverse-reify-and-reviewed-task-plans.md)). Asynchronous completion is checked at the **reconciliation** boundary (`wf-reconcile`) against acceptance criteria for formal compliance from the record alone -- not at task release and not again by whoever reads it.
