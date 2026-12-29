---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# Two-Ida Receipt Checking, Face Ida Summary Authoring, and Separate Summary Check

## Context and Problem Statement

Since 2026-12-25 the `ida` plugin runs a two-Ida receipt-checking chain: face Ida sends a lean assertion plus the user's verbatim request to her twin, the twin checks it with `verify_claims` before doing the work, and every worker claim passes both Idas on receipt. Until now the twin also wrote the user-facing **Summary**.

Live use through 2026-12-28 showed that a delegating twin drafts summaries that are too long and too context-heavy, and `ida-hooks` is opt-in and judges no succinctness. On 2026-12-28 the owner directed three changes:

1. **The twin returns its full justification (**Argument**); face Ida writes the **Summary** herself** under `plugins/ida/skills/rewrite/SKILL.md`.
2. **A separate check before delivery** confirms the **Summary** is fair to the **Argument** and succinct. The author never checks her own summary.
3. **Persistent failures are reported, not looped.**

All earlier rulings still bind: downward congruence lock, three checker actions (accept, reject, or fix an obvious uncontroversial error and accept), two-step ambiguity via `crew:pauli`, single-home reply style in `rewrite/SKILL.md`, `/nope` redos through a separate checked worker, and clearly marked unchecked delivery when `verify_claims` cannot run.

### Goal and Classification

- **Goal**: twin returns **Argument** only; face Ida checks it on receipt and writes the **Summary**; a non-author checker (`telegram-ida` on Telegram, `ida:summary-checker` on the console) confirms fairness and succinctness before delivery.
- **Principles served (`specs/VISION.md`)**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `Single source of truth`, `Proportion`, `Authority is what was asked`.
- **Classification**: `rule` (`specs/FRAMEWORK-CHANGE.md` step 2). Instruction changes in `plugins/ida` and `plugins/ida-telegram`, plus one agent definition. No hooks, no code, no universal axiom edits.
- **Why a new `summary-checker` agent**: `telegram-ida` exists only in `ida-telegram` (Claude only); `crew:james` lives in `crew` and would couple `ida` to it; reusing the twin loses cold-reader distance ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)); a third role inside `ida.md` would load ~160 lines of unrelated rules and keep `Agent` enabled. A small read-only agent is the narrowest fit.

## Considered Options

- **Change nothing**: the twin keeps authoring; contradicts the owner's direction, and `telegram-ida` checks transport but not fairness.
- **Face Ida checks her own summary on the console**: author and last checker are the same agent; violates "Ida cannot be relied on to check herself".
- **Rely on `ida-hooks` `/adjudicate`**: disabled by default in crew deployments, absent on OpenClaw, and runs no succinctness lens.
- **Twin returns Argument; face Ida writes Summary; separate checker verifies before delivery (chosen)**.

## Decision Outcome

Chosen option: **the last one**.

### Going down (unchanged)

- Face Ida sends `Twin hand-off from Ida:` with a lean assertion (goal, scope, acceptance criteria; no prescribed method) and the user's verbatim request. One twin per message or subject ([ADR 0013](0013-parallel-topic-grouped-delegation-fan-out.md)); fresh twin on `mid-tier` for each new unrelated turn ([ADR 0019](0019-subagent-mid-tier-default.md)); same-subject follow-ups and rejected handbacks go to the holding twin; `/nope` spawns a fresh twin.
- The twin runs a congruence-only `verify_claims` on the assertion and the verbatim request before locking goal and criteria. Ambiguity goes back as an internal rejection before `crew:pauli` has checked the knowledge base, and as a declarative **Argument** (no questions to the user) after.
- The twin routes workflow questions to `crew:bayard` first, places tasks via `crew:pauli`, and runs dependent peer hand-offs sequentially, checking each report verbatim on receipt ([ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md)).

### Coming up (changed)

1. **Twin returns **Argument** only.** It waits for every in-session subagent to pass the verbatim receipt check, then hands face Ida its full cited **Argument**: primary sources, plain-language names for every cited ID ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)), bounds, caveats, standing labels, actor attribution, requested verbatim review verdicts, and clean `hearsay-<8hex>` handles. It drafts no **Summary** and loads no reply-rewriting skill.
2. **Face Ida checks the **Argument** on receipt**: verbatim `verify_claims`, rejecting incomplete, objected, or unresolved-handle handbacks to the twin. This is the second Ida receipt check and yields her clean handle.
3. __Face Ida writes the **Summary**__ after loading `ida:rewrite` fresh each round: bottom line first, cold-readable, caveats and citations folded below ([ADR 0021](0021-ida-citations-below-the-fold.md)).
4. **A separate checker verifies it before delivery**:
   - **Telegram**: face Ida hands `telegram-ida` the message arguments (**Summary** only), the user's request, and the **Argument**. It checks send authorization, fairness to the **Argument**, succinctness and cold-readability, and channel formatting and folds, then posts **only the message**, **only if it passes**. On failure it posts nothing and returns the defects.
   - **Console**: face Ida spawns a fresh read-only `ida:summary-checker` (`mid-tier`) with the request, **Summary**, and **Argument**. It returns `PASS` (with its clean handle), fixes an obvious typo and passes, or returns defects. Face Ida emits nothing until it returns.
5. **No loops.** On rejection face Ida revises against the **Argument** and resubmits. If the **Summary** keeps failing without converging, she reports the exact unresolved defects to the user (directly on the console; on Telegram as a stopped-loop notice with no clean handle, which `telegram-ida` posts once authorization and format checks pass).
6. **`/nope`** follows the same shape: the redo worker returns an **Argument**; the caller checks it, writes the **Summary**, and sends both through a separate summary check.

### Delivery and Placement

- `plugins/ida/agents/{ida,summary-checker}.md` (with `.agy.yaml`) and `plugins/ida/skills/{rewrite,nope}/SKILL.md` build into the `ida` distributions for Claude Code, Cowork, `agy`, and OpenClaw (`build/clients/*.py`; `agy` strips `ida:`/`crew:` prefixes). `plugins/ida-telegram/{instructions/instructions.md,agents/telegram-ida.md}` serve Telegram checking.
- **Leakage**: standalone `crew` sessions are unaffected (peer routing is brief-conditioned); `summary-checker` loads only when spawned; sessions without `ida` keep sender-side `verify_claims`.

### Consequences

- Good: the agent talking to the user writes the **Summary** from a checked **Argument**, and an independent checker on every surface verifies it, even with `ida-hooks` disabled.
- Good: `telegram-ida` never posts the raw **Argument** or a failing summary, and persistent failures surface instead of looping.
- Bad: one extra subagent hop per substantive reply, and instruction-only gates stay voluntary at runtime.
- **What would show this wrong**: twins still returning a drafted **Summary**; console replies sent without `summary-checker` or Telegram sends bypassing `telegram-ida`; raw **Argument** posted to Telegram; bloated or unfair summaries passing; or repeated rejections looping.

## History

- **2026-12-25**: Replaced sender self-checks and the retired dual-mode plan with one mode-free two-Ida receipt-checking chain (`d6b8a1935` -> `7d40d1ffd`), removing hearsay exclusions from other agents, rewriting cross-plugin clauses functionally ([ADR 0015](0015-reference-instructions-by-function.md)), and adding downward `verify_claims`, three checker actions, per-turn twin concurrency, in-session subagent completion waits, and verbatim review-verdict exemptions.
- **2026-12-26**: Added prerequisite tool-lookup ordering, the two-step plain-prose ambiguity protocol, delegated-ask/role receipt fidelity, non-converging loop stops, `"Who you are"` twin routing, single-home `rewrite/SKILL.md` reply style, `/nope` fresh-twin redo routing with `agy` prefix stripping, and unchecked-warning delivery when `verify_claims` cannot run ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)).
- **2026-12-28**: Moved user-facing **Summary** authorship from the twin (which now returns **Argument** only) to face Ida, added the separate fairness-and-succinctness summary check before delivery (`ida-telegram:telegram-ida` on Telegram receiving the justification alongside the message and posting only the message if it passes; `ida:summary-checker` as the console stand-in), aligned `/nope`, and required reporting persistent summary-check failures to the user rather than looping.
