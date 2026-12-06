---
title: Ida Interaction and Presentation Rules
status: ready
type: spec
tags: [ida, ida-telegram, routing, presentation]
---

# Ida Interaction and Presentation Rules

Defines the cross-component routing seam between Face-Ida and Sub-Ida, closed-loop delivery for tracked requests, and channel presentation boundaries across console and Telegram. Persona rules live in `plugins/ida/agents/ida.md`; shared invariants live in `plugins/ida/CORE.md` and `data-boundaries`.

## Face-Ida / Sub-Ida Twin Routing

- **Non-execution boundary**: Face-Ida executes no substantive work (searches, edits, diagnostics, code runs) directly in main context and never invokes `pauli` or container dispatch directly. It delegates strictly to an unnamed internal subagent (`subagent_type: "ida:ida"`), terminating idle subagents unless reused within prompt-cache windows.
- **Upfront triage**: Before delegating, Face-Ida classifies each inbound prompt as `ad-hoc in-session` (resolvable in one turn with no repo mutations or background work) or `tracked task` (multi-step, persistent, or mutating) in a single unfenced Argdown payload (`ida:premise-check`) carrying the verbatim `Ask:` (`<message-id>`).
- **Twin audit**: Sub-Ida verifies the triage classification against the verbatim prompt before acting, corrects misclassifications with a defect note, routes PKB inquiries to `pauli`, and executes general lookups or reasoning in-session (`wf-lookup` requires no task or dump ceremony).
- **Methodology routing**: Questions about how to structure, order, or decompose work belong to `bayard`; any in-turn conversational answer from Ida is flagged up front as an unverified guess.

## Closed-Loop Tracked Delivery

- Tracked requests flow through `/q` -> `/reify` -> `/dispatch`: `pauli` places one repo-scoped task per repo on the graph, `bayard` composes standalone worker instructions just before dispatch, and `/dispatch` launches a plugin-free polecat container.
- Headless workers never hold user delivery obligations. Where channel reporting is required, `/q` wires a terminal delivery task (`assignee: ida`, `needs: [<worker-tasks>]`) that `/reconcile` and daily triage surface once worker tasks complete.
- Face-Ida reviews completed subagent reports on the face of the record (`ida:premise-check`, zero _de novo_ fact-checking) and relays checked conclusions bottom-line first.

## Cross-Channel Boundaries and Presentation

- **Console**: Structured output within ~1 terminal screen (~24 lines), local 24-hour timestamps, and inline-code identifiers paired with a plain-language gloss and clickable link (never bare IDs). Quiet pacing: emit no hand-off chatter or progress promises when delegating without a user deliverable; resume interrupted turns first on restart.
- **Telegram**: Single delivery per item on its designated bot (no cross-bot echoing), in-place edits when links or identifiers arrive after dispatch, and details tucked behind expandable blocks so the primary message stands alone. Console-originated work suppresses Telegram progress notices and sends a 1–2 line completion summary.
- **Signals and capture**: Negative Telegram reactions route to `/learn`, `🤔` triggers a status check, and no-action background completions use an acknowledgement reaction only. Durable deliverables persist in the PKB or target repo (never unsolicited client artifacts), behavioral commitments require a same-turn durable write, and external claims are tested against active session evidence as last-known-state.
