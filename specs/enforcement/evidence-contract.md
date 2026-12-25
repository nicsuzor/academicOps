---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
decisions: [ADR-0001, ADR-0005, ADR-0009, ADR-0010, ADR-0011]
tags: [enforcement, verification, evidence-contract, hearsay, hooks]
---

# Evidence Contract and Claim Checks

On the conversational-front-end plugin's supported clients (`Claude Code` and `agy`), the twin checks its answer with the claim checker before handing it back, and the user-facing agent owns the executive summary and checks it with the claim checker before delivery; a handback missing both a check handle and a standing label is sent back, and no answer is re-checked on receipt. The check is on the face of what was sent and never parses format. It asks whether the conclusion follows and answers the ask, whether each claim says where it comes from, and whether a supplied rule is broken. It does not decide how much proof is enough: a passed result is established for whoever receives it (`explanations-not-reasons`). The procedure is the claim-checking skill ([`hearsay`](../../plugins/crew/skills/hearsay/SKILL.md), which the claim checker's own checkers also load), and the Argdown form is defined in the plain-Argdown writing skill; this spec places the checks on each surface.

## Cross-surface evidence contract

- **Hearsay rule:** first-hand testimony stands; relays name their source; tools do not testify, so the agent that ran a tool ends the chain; accepted findings are not reopened.
- **Send back, never re-verify:** defined in [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md) (alongside handback conclusion-and-justification rules).
- **Short briefs:** a dispatching agent carries a short summary of the user's request and authority boundary, and trusts subagents and workers to do their job.
- **Briefs checked on receipt:** a receiving agent checks every incoming brief before acting and sends back any brief unfaithful to its ask, standing mandate, or governing workflow or conflicting with the axioms, never one that merely paraphrases, supplies context or pointers, or leaves out split parts of the ask; defined once in the [`do-one-thing`](../../plugins/crew/rules/none/do-one-thing.md) axiom, so it holds on every surface with or without the `ida` plugin, while the claim-check obligations below apply only on the bound surfaces listed under "Claim checks at the sender".
- **Telegram sender:** on Telegram, only `ida-telegram:telegram-ida` calls Telegram tools -- a single-sender boundary so outbound messages pass formatting, thread, and claim checks with the user-facing agent's draft sent unchanged (or its defects returned) rather than edited or sent directly by the drafting agent.
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repository or the configured knowledge base (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).

## Claim checks at the sender

The claim-checking service's base URL comes from the `HEARSAY_URL` environment variable, with no default.

- **`ida` plugin (`Claude Code` and `agy`, [`ida.md`](../../plugins/ida/agents/ida.md)):** no hooks. Ida's twin calls the MCP tool `verify_claims(claims=...)` (no `ask` parameter; default lenses) with its full cited answer and returns the checked plain prose unchanged with its bare `hearsay-<8hex>` handle (fixing `// restate gaps` or `// <module> objections`, or severing clean claims and labelling unchecked parts with their standing). Face Ida sends back a handback missing both a check handle and a standing label; otherwise she loads the user-facing rewriting skill (accommodations and voice), drafts the complete laid-out reply, calls `verify_claims(claims=...)` (handling unknown or expired twin handles per `hearsay://instructions`: inlining primary-source premises with plain disclosure, or sending back to the twin), and delivers the checked text unchanged with inserting her own returned `hearsay-<8hex>` handle as the sole permitted post-check edit. This is an instruction: nothing mechanical enforces it.
- **Telegram `send_rich_message` ([`channel-core.ts`](../../plugins/ida-telegram/src/core/channel-core.ts)):** before the message is sent, the server posts `{claims}` (the draft text, including collapsed `<details>` sections) to `${HEARSAY_URL}/adjudicate`. An unset `HEARSAY_URL` fails visibly without sending. Only a clean result sends; gaps, objections, or rejected input return to the agent unsent; an HTTP error, timeout, incomplete check, or unreadable reply fails the tool call and nothing is sent.
- **MCP `verify_claims`:** on clients without the `ida` plugin (OpenClaw), the user-facing agent calls `verify_claims(claims=...)` before replying.
- **Startup:** `SessionStart` injects `plugins/crew/CORE.md` on interactive Ida and `crew`-role sessions (omitted for non-Ida agents and polecat workers per [startup core routing](../agents/startup-core-routing.md)).
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's prompt.
- **Claim-checker caller contract:** wire parameters, response semantics, and caller obligations are owned by the claim checker's own specification ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`) rather than restated here.
- **Container and reconciliation boundary:** isolated worker containers have no knowledge-base access and hand back via their final output, held in the worker runner's run and event store. Whole-framework auditing is the owner's own knowledge-base work, software work completes in its owning repository's GitHub issue, and GitHub issues are the audit's output once the solution is determined ([the work-unit contract](task-contract.md); [ADR 0009](../decisions/0009-reverse-reify-and-reviewed-task-plans.md)). Asynchronous completion is checked at the **reconciliation** boundary against acceptance criteria for formal compliance from the record alone -- not at task release and not again by whoever reads it.
