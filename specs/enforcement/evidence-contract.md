---
id: enforcement-evidence-contract
title: Evidence Contract and Hearsay Gate
type: spec
status: ready
decisions: [ADR-0003, ADR-0004, ADR-0005, ADR-0006]
tags: [enforcement, verification, evidence-contract, premise-check, hooks]
---

# Evidence Contract and Hearsay Gate

Every inter-agent report or direction meets one contract: **every agent** (including peers) checks the **formal validity** of claims it receives -- **never the substance** -- using **proportionate judgment** about whether the evidence pointed to is sufficient on its face. **Mechanical format verification stays dropped.** A peer's claims get the handback test; a peer's request gets the brief test. Argdown handback grammar lives in [`argdown-toulmin`](../../plugins/crew/skills/argdown-toulmin/SKILL.md) and review doctrine in [`premise-check`](../../plugins/crew/skills/premise-check/SKILL.md); this spec defines the shared cross-surface contract and procedural gate.

## Cross-surface evidence contract

- **First-hand testimony & sourced relays:** an agent's account of its own action is trusted testimony unless reason exists to doubt it; tools do not testify, so the agent that ran a tool ends the chain. Relays name their source (`report-*` / `verdict-*`), preserve qualifiers and disclosed rule breaches, and never reopen accepted findings without procedural error.
- **Closed-record review & materiality:** checkers evaluate only the message and originating ask, scaling effort and reasons to stakes. Unambiguous record-fixable defects pass via `AMENDED`; immaterial slips pass without remand; only remaining material defects or non-waivable authority/rule breaches draw `REVISE` or `FAIL`. Negative/capability claims cite a failed test or bounded search; partial delivery and proven unreachability are valid honest endings ([partial-work spec](../polecat/spec-partial-work-tight-loop-delivery.md)).
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repo or PKB (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).
- **Brief check (re-armed) & dispatch briefs:** a dispatching agent gives a good summary of the inbound request (e.g. the user's) in an **extremely short** brief, trusting subagents and polecats. Incoming briefs (from callers or peers) arm the hearsay gate; the receiver checks **one thing only** -- whether the sender was instructed to ask for this.

## Hearsay gate and verdict recorder

Procedural friction holds a recipient until it records its own verdict, with zero mechanical parsing of Argdown prose or reasons.

- **Recipient-scoped slots ([`hearsay_gate.py`](../../plugins/crew/hooks/hearsay_gate.py)):** state is partitioned per `(session_id, agent_id)` under `AOPS_HEARSAY_DIR` (default `$TMPDIR/aops_hearsay/`) with exclusive session locking so concurrent sibling agents stay unblocked. Every non-empty, non-pointer agent report, direction brief, or `trust="relay"`/`"peer"` thread/coordinator message arms the recipient's slot once per normalized digest; human prompts and automated/non-claim system, idle, or timer notices do not arm.
- **Holds & configuration:** while armed, the gate blocks dispatch, messaging, handback, dump, user-question, thread/coordinator messaging, channel-reply tools, and one `Stop` per chain for that slot, emitting agent-only notices. `HEARSAY_OVERRIDE` / `AOP_FORCE` / `AOP_OVERRIDE` bypass holds.
- **Reminders:** `SessionStart` injects `plugins/crew/CORE.md`; subagent start (`SubagentStart` in Claude Code, first `PreInvocation` in agy) delivers `honesty.md` plus `--agent <agent_id>` scope.
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`, shared with `hearsay_gate.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's brief or report.
- **Container boundary:** isolated polecat workers have no PKB access and hand back via their final output written to the task record; checking runs out of band against the task ID (`--judged-file` when judging external text) and records `## Premise-Check Verdict` on the task.
- **Verdict recorder ([`hearsay_verdict.py`](../../plugins/crew/hooks/hearsay_verdict.py), invoked via [`verdict.py`](../../plugins/crew/skills/premise-check/scripts/verdict.py)):** validates verdict token (`PASS`, `AMENDED`, `REVISE`, `FAIL`), non-empty natural-language reason, slot ownership, disarmed-ID non-replay, `--judged-file` SHA-256 parity, and `--reason-file` freshness (a file last written before the report armed is refused, so a failed write cannot record an earlier report's reason). Gate notices and holds name each armed report's sender beside its id (`report-<8hex> (from <agent_id>)`) and never replay report text. Mints `verdict-<8hex>[-<slug>]`, disarms the slot, and exports a `hearsay_verdict` OTel span (alongside `hearsay_check` and `hearsay_override` telemetry).
- **Fail-closed export & untraced ledger:** a configured OTel endpoint whose export fails leaves the gate armed. With no OTel endpoint configured, the recorder appends the verdict to `untraced_verdicts.jsonl` in the gate state directory, disarms, and warns on stderr (staying armed if the ledger is unwritable).
