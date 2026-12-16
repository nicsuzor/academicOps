---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
decisions: [ADR-0003, ADR-0004, ADR-0005, ADR-0006]
tags: [enforcement, verification, evidence-contract, premise-check, hooks]
---

# Evidence Contract and Claim Checks

Every inter-agent message -- upward handbacks, downward briefs, and peer messages -- meets one contract: load-bearing claims carry checkable inline evidence proportionate to stakes (or a stated failure reason), and every receiving agent (including peers) conducts **closed-record administrative-law judicial review** on the message alone -- checking formal validity on its face, never the substance, with zero mechanical parsing or format verification (never rejecting or remanding over prose layout, Argdown syntax, or `#format` when claims, sources, and support are clear). Optional Argdown handback style lives in [`argdown-toulmin`](../../plugins/crew/skills/argdown-toulmin/SKILL.md) and review doctrine in [`premise-check`](../../plugins/crew/skills/premise-check/SKILL.md); this spec defines the shared cross-surface contract and the checks at user-facing boundaries.

## Cross-surface evidence contract

- **Formal hearsay check (claims & handbacks):** every agent (including peers) checks the formal validity of claims it receives, never the substance, evaluating four dimensions weighed proportionately to claim complexity and importance: (1) epistemic basis and source attribution, (2) logical integrity, (3) internal consistency, and (4) proportionate evidence sufficiency. An agent's account of its own action is trusted testimony unless reason exists to doubt it; tools do not testify, so the agent that ran a tool ends the chain. Relays name their source (with its `verdict_id` where one exists), preserve qualifiers and disclosed rule breaches, and never reopen accepted findings without procedural error.
- **Closed-record review & materiality:** checkers evaluate only the message and originating ask, scaling effort and reasons to stakes. Unambiguous record-fixable defects pass via `AMENDED`; immaterial slips pass without remand; only remaining material defects or non-waivable authority/rule breaches draw `REVISE` or `FAIL`. Negative/capability claims cite a failed test or bounded search; partial delivery and proven unreachability are valid honest endings ([partial-work spec](../polecat/spec-partial-work-tight-loop-delivery.md)).
- **Brief check & short briefs:** for incoming briefs and requests the receiver checks **one thing only: was the sender instructed to ask for this**, ruling `PASS` when authorized or `REVISE` when derivation is missing or unclear, without declining handed work. A dispatching agent includes a good summary of the inbound request (e.g., the user's request) and keeps briefs extremely short, trusting subagents and workers to do their job.
- **Peers:** peer messages are dual-tested by content -- a peer's claims get the handback test, and a peer's request gets the brief test.
- **Telegram sender:** on Telegram, only `ida-telegram:telegram-ida` calls Telegram tools, sending the user-facing agent's draft unchanged or returning its defects.
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repo or PKB (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).

## Claim checks at the sender

Every message is checked once, as its sender tries to finish it; the sender revises. Receivers do not re-check: a report that does not hold up on its face goes back to its author, and nobody looks its facts up to cure it. The claim-checking service's base URL comes from the `HEARSAY_URL` environment variable, with no default.

- **Claude Code, `ida` plugin ([`ida.py`](../../plugins/ida/hooks/ida.py)):** one command hook script. `UserPromptSubmit` keeps each prompt under its `prompt_id` unless an agent or a notification wrote it. `Stop` posts Ida's reply, with the prompt kept under the same `prompt_id` as `ask` (no exact match, no `ask`: the service reports the ask as not assessed), to `${HEARSAY_URL}/hooks/claude-stop`. `SubagentStop` (outside auto mode) and `PreToolUse` on `SubagentHandback` post a sub-agent's report with no `ask`; the report opens by restating what it was asked. A first failure goes back to the sender; a revised message that still fails goes through with one visible line. Unset or unreachable: one visible line, never a block.
- **Telegram `send_rich_message` ([`channel-core.ts`](../../plugins/ida-telegram/src/core/channel-core.ts)):** before the message is sent, the server posts `{ask, claims}` to `${HEARSAY_URL}/adjudicate` (using the service's `[routes.adjudicate]` provider default), where `ask` is the latest inbound prompt in full (not the 240-character turn log) and `claims` is the draft text. `PASS` or `AMENDED` sends; `REVISE` or `FAIL` returns the service's reply to the agent unsent; an HTTP error, timeout, or reply with no verdict fails the tool call and nothing is sent.
- **MCP `verify_claims`:** on clients without the `ida` hooks (`agy`, OpenClaw), the user-facing agent calls `verify_claims` with the user's verbatim prompt as `ask` before replying.
- **Startup:** `SessionStart` injects `plugins/crew/CORE.md` on interactive Ida and `crew`-role sessions (omitted for non-Ida agents and polecat workers per [startup core routing](../agents/startup-core-routing.md)).
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's prompt.
- **Container boundary:** isolated polecat workers have no PKB access and hand back via their final output written to the task record; the supervising agent checks that record out of band.
