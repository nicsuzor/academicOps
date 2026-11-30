---
status: "accepted"
date: 2026-11-30
decision-makers: ["user"]
---

# Gate Thread and Coordinator Traffic in Both Directions, and Record Untraced Verdicts

> **Amended 2026-11-30 (Nic):** the Departure half (item 2, `outgoing_review_handler`) is removed because it deadlocked senders. Arrival and the held-while-armed tools stand. Messages an agent sends straight to the user are not mechanically enforced; instructions will cover them separately. The live test below applies to arrival only.

## Context and Problem Statement

On 30 Nov the user found that a coordinator relayed a thread's report with no check, and said: "you either figure out a way to include 'thread-to-coordinator messages' in the hook, or you figure out a way to prevent yourself from doing any thinking directly and prevent your threads from sending anything back that hasn't been checked. I don't want to hear from ANYONE who hasn't gone through a review." Four gaps surfaced the same day:

1. Direct messages between a thread and a coordinator (hearthbot `message_coordinator`) reach the recipient as `<coordinator-relay>` or `<relay from="thread"|"coordinator">` blocks, or as `thread-message` wakes. The gate listed none of these envelopes, so no relay armed it.
2. Nothing stopped a thread from sending an unchecked claim out.
3. The review steps tested the logic and the ask's words, not whether the work served the ask's purpose: a scheduling rule written into an executor-facing workflow passed, though only schedulers can act on it.
4. With no OTel endpoint, `verdict.py` refused and left the gate armed, so the hold text pushed a checker toward silence. Separately, Ida's framework filings reached the graph with no assignee and inconsistent tags, so nothing picked them up.

## Considered Options

- Tell agents in instructions to check relays and outgoing sends, with no hook support.
- Arm on the new envelopes and gate outgoing hearthbot sends in the hook, matching a recorded review to the exact text.
- Gate every outgoing tool call of every kind, including bare acknowledgements.

## Decision Outcome

Chosen option: arm on the new envelopes and gate outgoing hearthbot sends in the hook, because both halves are enforceable on hook points the harness already exposes (`UserPromptSubmit` for arrival, `PreToolUse` with matcher `*` for sends), and an instruction alone had already failed.

1. **Arrival.** `coordinator-relay` and `relay` join the peer envelope names in `hearsay_gate.py` (one tuple drives every regex), `thread-message` wakes from `agent`, `thread` or `coordinator` arm like `thread-activity` wakes, and a message marked `trust="relay"` or `trust="peer"` in any `<wake>`, whatever its reason (for example `mention`), arms too; `trust="principal"` never does. The exact tag names come from the coordinator's description of the relay blocks, not from the harness source; a live test must confirm them.
2. **Departure.** `outgoing_review_handler` refuses a hearthbot `post_message`, `message_coordinator`, `message_thread`, `edit_message`, `update_progress_checklist`, `request_decision` or `post_widget` (every call that puts text in front of Nic) unless a `PASS` or `AMENDED` verdict is recorded for the normalized digest of that exact text; `verdict.py --judged-file <draft>` records it. Exactly `[no claim]` passes as a bare acknowledgement. An edit invalidates the review. For a call with no `text`, `message` or `body` field, the reviewed text is every string in the input (question, options, checklist lines, widget text), newline-joined in input order; the refusal prints it. `message_coordinator`, `message_thread` and `update_progress_checklist` are also held while a slot is armed.
3. **Purpose test.** `premise-check` step 4 gains purpose fit: does the work serve the original ask and its purpose, and can its audience act on it.
4. **Untraced verdicts.** With no endpoint at all, retry cannot help, so the verdict goes to a local `untraced_verdicts.jsonl`, the gate disarms, and the result and stderr say `untraced`. Export failures against a configured endpoint still fail closed. The ledger is durable within the container, not shipped elsewhere.
5. **Framework filings.** Ida's own instructions (`plugins/ida/agents/ida.md`) require `assignee: prime` and the tag `from-ida` on every framework filing.

### What a hook cannot do

- The hook cannot judge whether a send "carries a claim". It matches on the exact text and treats everything but `[no claim]` as a claim, so a checker must record a review even for a short message.
- The hook cannot stop a coordinator from _thinking_ before a relay arrives; it can only hold sends and require a recorded review. A sender who skips the review is blocked at the send; a recipient who ignores an armed gate is blocked at dispatch, messaging and stop.
- A review recorded by the same agent that wrote the text is not prevented by the hook. Independence of the checker rests on the workflow.
- Filing fields (item 5) are an instruction, not a hook: the PKB creation tool is not on this plugin's hook path. The Ida deployment's own filing instruction, kept outside this repository, needs the same line.

### Consequences

- Good, because relays and thread output are checked on the same footing as subagent handbacks.
- Good, because a checker without tracing can still speak and leaves a durable, flagged record.
- Bad, because every claim-bearing send needs a review step first, and the original text must be sent unchanged.
- Bad, because the relay tag names are unconfirmed against the harness until a live test.

### Live test

A live thread needs a release (so the plugin version bumps) and a plugin sync into the thread's environment; then the thread attempts `message_coordinator` with an unreviewed claim (expect a refusal), records a review, resends (expect success), and the coordinator confirms a relay arrival arms its gate.
