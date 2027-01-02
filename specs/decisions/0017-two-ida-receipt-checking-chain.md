---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Single `ida` Plugin and Mode-Free Two-Ida Receipt-Checking Chain

## Context and Problem Statement

Every agent-to-agent hand-off and user-facing summary on interactive surfaces shares one failure class: an author certifying its own work misses unsupported claims, dropped constraints, bloat, and cold-reader gaps. In addition, callers running a 4-lens summary check (`logic`, `hearsay`, `axioms`, `summary`) over `hearsay_verify_claims`'s single-string `claims` contract fail in two ways when the input contract is underspecified:

1. **Missing-handle absence bloat**: Passing a concise **Summary** without citing Step 2's clean `hearsay-<8hex>` receipt handle causes `logic`, `hearsay`, and `axioms` to reject absence/audit conclusions under `honest-epistemics`, forcing multi-round rewrites that inline raw search commands and untouched inventories above the fold.
2. **Bundled-Argdown layout rejections**: Prepending the user ask and unfolded **Argument** above **Summary** inside `claims` causes `summary` to reject the payload for burying the takeaway beneath unfolded Argdown.

The governing class stops at Telegram (`ida-telegram:telegram-ida` receives structured message tool calls alongside **Argument**), at tool-call results (tools do not testify, including channel send acknowledgements), and at single-agent turns without a prior receipt handle (which place required search evidence below the fold per [ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)).

### Goal, Principles, and Classification

- **Goal**: Ship one universal `plugins/ida` plugin (always-on base layer plus additive [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md) Serious persona) running the concise outcomes-only two-Ida chain: twin opens **Argument** with what was asked and returns cited **Argument** only; face Ida receipt-checks it, drafts **Summary** under `ida:rewrite` citing Step 2's clean `hearsay-<8hex>` handle, and verifies **only `Summary`** via console 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (retaining both Step 2 and Step 3 handles) or `ida-telegram:telegram-ida` on Telegram.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates Serious-persona, `/nope`, and `SURFACE-INIT.md` verification instructions, retires `agents/summary-checker.{md,agy.yaml}`, and consolidates `plugins/ida`. Zero universal axiom edits.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Agent hand-offs in `agents/ida.md`, user-facing **Summary** delivery (console, Telegram, `"Who you are"`), `/nope` redos, and `SURFACE-INIT.md` 4-lens checks.
  - **Surface**: `plugins/ida/agents/ida.md`, `plugins/ida/skills/{rewrite,nope}/SKILL.md`, `plugins/ida-telegram/agents/telegram-ida.md`, and `SURFACE-INIT.md`.
  - **Scope**: Serious-persona sessions, `/nope`, `SURFACE-INIT.md` callers, and Telegram sends; tool-call results excluded.
  - **Lightest-first justification**: 2027-01-01 console trials showed concise summaries rejected across 3 rounds without Step 2's handle and rejected by `summary` when **Argument** was prepended, while passing round 1 when **Summary** alone cited Step 2's handle. Instruction contract clarity fixes both with zero new hooks; mechanical fallback remains in `plugins/ida`'s root `Stop` hook ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)).

## Considered Options

- **Option 1: Change nothing** -- Keeps the underspecified `"against the user's verbatim ask and twin's checked verdict"` console prompt, preserving both absence-bloat loops and bundled-Argdown rejections.
- **Option 2: Clarify or cut without requiring Step 2's handle inside `Summary`** -- Drops unfolded **Argument** from `claims`, while concise absence summaries still fail `honest-epistemics` without raw search scope above the fold.
- **Option 3: Add multi-field wire parameters or retire `ida-telegram:telegram-ida` everywhere** -- Rejected because `hearsay_verify_claims` already resolves cited `hearsay-<8hex>` handles from RAM (and an ask-opening **Argument** carries ask context there), while `telegram-ida` owns Telegram sender isolation, authorization, and `<details>` fold checks.
- **Option 4: Single `plugins/ida` plugin, ask-opening `Argument`, Summary-only console 4-lens `hearsay_verify_claims` citing Step 2's `hearsay-<8hex>` handle (retaining both handles on delivery), and `telegram-ida` on Telegram (chosen)** -- Passes round 1 cleanly via RAM handle resolution with zero extra subagent hops, while keeping `agents/ida.md` and `skills/nope/SKILL.md` concise by relying on `CORE.md` and MCP server instructions for tool and handle mechanics.

## Decision Outcome

Chosen option: **Option 4**.

1. **Downward delegation & receipt checks ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md))**: Face Ida never answers directly; runs `ida:reify` when applicable (always including pre-flight fact checks before costly/irreversible runs per [ADR 0028](0028-pre-flight-fact-check-before-costly-runs.md) and count/scope checks before bulk deletes per [ADR 0023](0023-isolated-test-kb-and-bulk-delete-confirmation.md)); and spawns an `ida:ida` twin on a model suited to the complexity of the work per new message ([ADR 0013](0013-parallel-topic-grouped-delegation-fan-out.md), [ADR 0019](0019-subagent-mid-tier-default.md)) with task criteria (+ omissions and why) plus the verbatim ask as _evidence_ (reusing the holding twin for follow-ups/rejections; fresh twin on `ida:nope`). Both Idas run `hearsay_verify_claims(claims=...)` verbatim on every incoming agent message (**accept**, **reject** naming the defect, or **fix an obvious uncontroversial error and re-check**; tool-call results and send acknowledgements excluded).
2. **Upward `Argument` and `Summary` verification**:
   - Twin checks Ida's brief and every helper subagent return via `hearsay_verify_claims`, then returns cited **Argument** only -- opening with what was asked and its conclusion (`CORE.md`), plain-English domain ID glosses, and `{environment}`, `{version}`, `{repo}` on `"Who you are"` turns.
   - Face Ida receipt-checks **Argument**, drafts **Summary** under `ida:rewrite` ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)) citing relied-on sources plus Step 2's clean `hearsay-<8hex>` handle below the fold ([ADR 0021](0021-ida-citations-below-the-fold.md); or inline under a length limit), and verifies **Summary** before delivery:
     - **Console**: passes **only `Summary`** (citing Step 2's live handle; refreshing Step 2 once if expired) to `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` and delivers verbatim retaining both Step 2 and Step 3 `(hearsay-<8hex>)` handles with no subsequent tool call (triggering root `Stop` fast-path per [ADR 0027](0027-ida-hooks-outbound-claim-check.md)).
     - **Telegram**: passes exact Telegram tool calls (**Summary** only, carrying Step 2's handle or outage marker), ask, and supporting **Argument** (+ handle) to `ida-telegram:telegram-ida`, which verifies authorization, claims and fairness (`ida:hearsay`, since summaries or base-layer sends may arrive unchecked), accommodations (`ida:rewrite`), and `<details>` folds before posting.
   - **Stops, outages, `/nope`, and `"Who you are"`**: Non-converging rejections stop cycling and report verbatim unresolved defects with no clean handle (via `telegram-ida` on Telegram); outages after retry fall back to read-checking marked unchecked with the verbatim error and no clean handle ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)). [`nope/SKILL.md`](../../plugins/ida/skills/nope/SKILL.md) specifies only redo commissioning (fresh worker from primary sources with prior answer marked `"rejected, unchecked"` and error explanation) plus standard receipt/summary verification; `"Who you are"` routes session facts through the same chain.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Serious-persona sessions (`agents/ida.md`), `/nope` callers, `SURFACE-INIT.md` callers, and Telegram sends (`telegram-ida`).
- **Delivery**: `build/build.py` and `build/clients/{claude,agy,openclaw}.py` build `agents/ida.md` and `skills/{rewrite,nope}/SKILL.md` into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`agy` strips `ida:` prefixes; `observed` via `make build`, post-change runtime adherence `inferred`). `ida-telegram` builds for Claude Code (`observed`); `SURFACE-INIT.md` delivers on manual paste (`inferred`).
- **Leakage**: Base-layer sessions without `--agent ida:ida` / `--agent ida` and non-`ida:ida` subagents do not load `agents/ida.md`'s body (`read`); `ida-telegram` ships to Claude Code only.
- **Placement**: Stating only the two-Ida workflow boundary in `agents/ida.md` (leaving general handback/MCP mechanics to `CORE.md` and MCP server instructions, style to `rewrite/SKILL.md`, and redo delta to `nope/SKILL.md`) reaches every caller without duplicating protocols across skills.

### Consequences

- Good: concise summaries pass console 4-lens checks on round 1 via RAM handle lookup with both handles retained, zero extra subagent hops, and substantially less prompt prose across `ida.md` and `nope/SKILL.md` (`2,238 -> 884 words`, a 60% reduction vs `v3`).
- Bad: expired short-TTL Step-2 handles require one Step-2 refresh before Step 3, console ask-coverage relies on twin's stated ask inside **Argument**, and `summary`-lens server availability is required for checked console delivery.
- **What would show this decision wrong**: console Step 3 calls omitting Step 2's handle and bloating above the fold, prepending unfolded **Argument** into `claims`, dropping unanswered-ask checks, omitting `(hearsay-<8hex>)` handles (or outage markers), bypassing `telegram-ida`, or looping on repeated rejections.

## History

- **2026-12-25 to 2026-12-28**: Established the mode-free two-Ida receipt-checking chain (`d6b8a1935`, `7d40d1ffd`), loop stops, `"Who you are"` routing, `/nope` fresh-twin redos, outage warnings ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)), and face-Ida **Summary** authorship with non-author checking.
- **2026-12-31**: Consolidated into single `plugins/ida` plugin and retired `summary-checker` for console 4-lens `hearsay_verify_claims` while keeping `telegram-ida` on Telegram.
- **2027-01-01 to 2027-01-02**: Specified ask-opening **Argument**, Summary-only console 4-lens checks citing Step 2's handle (with TTL refresh and dual-handle retention), and slimmed `ida.md`, `nope/SKILL.md`, `telegram-ida.md`, and `SURFACE-INIT.md` to outcomes-only contracts without cross-file duplication.
