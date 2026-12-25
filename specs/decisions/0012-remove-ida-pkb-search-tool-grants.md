---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
---

# Remove Knowledge-Base Search Tool Grants From Ida's Agent Definition

## Context and Problem Statement

Commit `d0802100b` originally added all ten read-only `mcp__pkb__pkb_*` tools to `plugins/ida/agents/ida.md` when Ida was allowed to read and search the knowledge base directly. Later changes (`4ca8f8519`, `943096fcc`, and [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) narrowed Ida's read-only knowledge-base tools strictly to `"reading a record already named, not for searching"` and routed knowledge-base lookups to `crew:pauli`, but left `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` (previously lines 17 and 23) in the frontmatter `tools:` allowlist.

As a class, stale search tool grants in a shared agent allowlist that contradict a narrowed delegation rule let fast-tier models bypass crew delegation (`crew:pauli`) and its scope discipline (default-scope searches and stop-on-empty bounds). Repeated live Claude Code failures show loaded instructions alone do not hold:

- **Pre-`v2.0.1-rc.8`**: live test showed the twin searching the knowledge base directly instead of delegating to `crew:pauli` (specific tool name and model tier unspecified in commit message); addressed by wording fix `4ca8f8519` (`v2.0.1-rc.8`).
- **`v2.0.1-rc.8`**: rerun on Claude Code again showed the twin searching directly (specific tool name and model tier unspecified in commit message); addressed by wording fix `943096fcc` (`v2.0.1-rc.9`, which is the fix commit, not a cited failing release).
- **`v2.0.1-rc.16`** (after ADR 0011's routing split `a35276c55`): across 6 fast-tier Claude lookup runs, twins invoked `mcp__pkb__pkb_search` directly in **5/6** runs (1/6 delegated to `crew:pauli`), also invoked `mcp__pkb__pkb_locate` directly in **2/6** runs, and widened `pkb_search` unasked (`tiers: "all"`, `include_done: true`, `include_superseded: true`) in **1/6** run; **9/9** mid-tier Claude lookup runs and all `agy` runs delegated cleanly. Zero calls hit `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks`.
- **`v2.0.1-rc.17`** (with this record still unbuilt): reproduced the same pattern -- fast-tier Claude twins called `pkb_search` directly in **5/6** single-turn lookup runs (the 1 passing run escalated the twin to mid-tier; 1 run widened all four scope flags after a claim-check scope gap), while mid-tier Claude and `agy` runs delegated cleanly.

Current position in `plugins/ida/agents/ida.md`: `mcp__pkb__pkb_search`, `mcp__pkb__pkb_locate`, and the four remaining discovery, listing, and retrieval grants (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) have been removed from the frontmatter `tools:` allowlist, leaving `mcp__pkb__hearsay_verify_claims` and the 4 retained `mcp__pkb__pkb_*` tools (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`, `pkb_status`); line 64 restricts those tools to `"for reading a record already named, not for searching"`.

How should `plugins/ida/agents/ida.md` enforce its existing `"not for searching"` boundary without breaking legitimate named-record reads or altering the ADR 0011 routing sentence?

**Implementation status**: Accepted and built for the 2026-12-24 removals. The original two-line removal (`mcp__pkb__pkb_search`, `mcp__pkb__pkb_locate`) passed Step 6 independent review on `7aca23276`, and the 2026-12-24 four-line amendment (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) passed Step 6 independent review on `06224b662` (PR #3962 comment `8029073694`); awaits Step 10 full review before merge. A **2026-12-25 proposed amendment** restricting Ida's `Agent` tool allowlist to authorized delegation targets (below) is **held unbuilt** pending independent Step 6 alignment and axiom review.

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida/agents/ida.md`'s frontmatter `tools:` allowlist with its existing delegation rule (`plugins/ida/agents/ida.md:64-66`, [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) by removing `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate`, retaining:
  - named-record reads: `pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`;
  - explicit identifier/title resolution: `pkb_resolve`;
  - prompt-based retrieval briefing (builds a bounded `<pkb-context>` pointer brief via retrieval and reranking): `pkb_hydrate`;
  - index-freshness and queue diagnostics: `pkb_status`;
  - listing tools: `pkb_list_documents`, `pkb_list_tasks`;
    and leaving ADR 0011's verbatim routing sentence unchanged.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` to block calls that loaded instructions already forbid is a mechanism that holds agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/`.

## Considered Options

- **Option 1: Change nothing** -- Would have kept `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` in `plugins/ida/agents/ida.md` frontmatter, preserving the contradiction with `plugins/ida/agents/ida.md:64` where fast-tier Claude twins bypass `crew:pauli` (`pkb_search` in 5/6 lookup runs and `pkb_locate` in 2/6 in `v2.0.1-rc.16`; `pkb_search` in 5/6 single-turn lookup runs in `v2.0.1-rc.17`).
- **Option 2: Clarify or cut existing text only** -- Already attempted twice (`4ca8f8519` for pre-`v2.0.1-rc.8`, `943096fcc` for `v2.0.1-rc.8`) plus ADR 0011's routing split (`a35276c55`). Loaded instructions alone proved insufficient on fast-tier Claude twins in `v2.0.1-rc.16` and `v2.0.1-rc.17`.
- **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:` (chosen)** -- Smallest subtraction matching the cited failure pattern (`pkb_search` and `pkb_locate`) and `plugins/ida/agents/ida.md:64`'s `"not for searching"` boundary, keeping named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), `pkb_resolve`, `pkb_status`, `pkb_hydrate`, and `pkb_list_documents`/`pkb_list_tasks` intact.
- **Option 4: Remove all read-only PKB tools (or also `pkb_hydrate`, `pkb_list_documents`, `pkb_list_tasks`), or split face and twin into separate agent definitions** -- Removing named-record reads breaks legitimate named-record access such as personal style guides referenced in `plugins/ida/skills/rewrite/SKILL.md:61`. Removing `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks` lacks a cited failure pattern (0 calls observed in `v2.0.1-rc.16` Claude lookup telemetry and `v2.0.1-rc.17` judge reports; `.agents/rules/enforcement-changes.md`). Splitting face and twin duplicates the persona for no benefit because face Ida never researches or searches either (`plugins/ida/agents/ida.md:35`).

## Decision Outcome

Chosen option: **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:`** (built after Step 6 independent review passed on `7aca23276`; zero body wording changes to `plugins/ida/agents/ida.md:64-70` and zero axiom edits).

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md` frontmatter `tools:` only (no hooks, no `plugins/crew/rules/` changes).
- **Scope**: Removes the two search/locate tools only; enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification & cited failure pattern**: Instructions alone failed pre-`v2.0.1-rc.8` (fixed by `4ca8f8519` / `v2.0.1-rc.8`), on `v2.0.1-rc.8` (fixed by `943096fcc` / `v2.0.1-rc.9`; tool name and model tier unspecified in commit messages), in `v2.0.1-rc.16` (5/6 fast-tier Claude lookup runs called `pkb_search`, 2/6 called `pkb_locate`, 1/6 widened unasked; 9/9 mid-tier delegated), and in `v2.0.1-rc.17` (5/6 fast-tier Claude single-turn lookup runs called `pkb_search`, 1/6 escalated to mid-tier and delegated, 1 widened all four scope flags after a claim-check scope gap). Deleting two stale frontmatter lines inherited from `d0802100b` is lighter than adding hooks or scripts.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` frontmatter rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin (primary target) and face Ida (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/claude.py:153-161` (`read`) passes `mcp__*` entries verbatim into the built Claude `ida` agent (`observed`: `tests/test_build.py:1767` asserts `mcp__pkb__pkb_search` pass-through on a synthetic plugin; `tests/test_build.py:1796-1804` asserts `mcp__pkb__hearsay_verify_claims` and `Skill` in `ida-claude`; also observed in `v2.0.1-rc.16` and `v2.0.1-rc.17` live streams). Claude Code enforces `tools:` on both face and twin `ida:ida` sessions (`observed`).
  - **OpenClaw**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/openclaw.py:96-104` (`read`) uses `process_agent_tools_claude`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: In `build/clients/agy.py:239` (`read`), `resolve_client_agents(agents_dir, "agy")` runs first; via `build/agents.py:60,93-108` (`read`; `merged = {**base_fm, **overlay_fm}`), `plugins/ida/agents/ida.agy.yaml` (`read`) replaces `ida.md`'s `tools:` key completely with 8 native `agy` tools and zero `mcp__*` entries _before_ `process_agent_tools_agy` (`build/tools.py`) executes (`observed` in `tests/test_build.py:1770-1788` and `v2.0.1-rc.16`/`v2.0.1-rc.17` live runs). `build/tools.py:113-114,163-167` (`read`) is the general fallback path that drops `mcp__*` entries for agents without an `.agy.yaml` `tools:` overlay, not the branch executed for `ida`. Therefore this change has **no mechanical effect on `agy`**, where Ida and her twin remain governed by `plugins/ida/agents/ida.md:64`'s instruction (which held across `v2.0.1-rc.16` and `v2.0.1-rc.17` `agy` runs).
  - **Prompt hydration hook**: `plugins/crew/hooks/handlers.py` (`read`) calls `pkb_search` over HTTP from the hook process outside the agent's `tools:` allowlist, so `UserPromptSubmit` hydration is unaffected.
- **Leakage and effect on face, twin, and `agy`**:
  - **Face Ida (Claude Code / OpenClaw)**: Also loses `pkb_search` and `pkb_locate` because face and twin share `plugins/ida/agents/ida.md`. Face Ida never answers or researches directly (`plugins/ida/agents/ida.md:35`); `plugins/ida/skills/rewrite/SKILL.md:61` reads named style-guide records via retained `pkb_get_document`. Zero functional loss; aligns face Ida's tool surface with her role.
  - **Twin Ida (Claude Code / OpenClaw)**: Loses `pkb_search` and `pkb_locate`, blocking direct knowledge-base searches and routing them to `crew:pauli` (`plugins/ida/agents/ida.md:64-66`), while retaining named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), explicit identifier/title resolution (`pkb_resolve`), prompt-based retrieval briefing (`pkb_hydrate`), index-freshness and queue diagnostics (`pkb_status`), and listing tools (`pkb_list_documents`, `pkb_list_tasks`).
  - **`agy`**: No mechanical effect (MCP tools attach unfiltered); remains instruction-governed by `plugins/ida/agents/ida.md:64`.
  - **Outside `ida` sessions**: None (`plugins/ida/agents/ida.md` loads only in Ida and twin sessions; `crew:pauli` retains full knowledge-base search access).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Ida on Claude Code and OpenClaw; no other file grants these tools to Ida.

### Consequences

- Good, because it removes the contradiction between `plugins/ida/agents/ida.md`'s frontmatter and line 64, stops fast-tier Claude twins from bypassing `crew:pauli` and widening search scope via `pkb_search` or `pkb_locate`, deletes two stale grants from `d0802100b`, and adds no hooks or persona duplication.
- Bad, because it has no mechanical effect on `agy` due to unfiltered MCP attachment.
- Bad, because `pkb_hydrate` (prompt-based retrieval briefing), `pkb_list_documents`, and `pkb_list_tasks` remain granted and rely on instructions.
- Bad, because if a future face or twin flow genuinely needs knowledge-base search without `crew:pauli`, it must route through `crew:pauli` or revisit this record.

### What Would Show This Decision Wrong

- Legitimate named-record reads failing without `pkb_search` or `pkb_locate`.
- Fast-tier Claude twins pivoting to `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks` to search instead of delegating to `crew:pauli`.
- `agy` twins searching directly despite `plugins/ida/agents/ida.md:64`.

### 2026-12-24 Accepted Amendment (Remove Remaining Discovery and Listing Tool Grants -- Built)

**Implementation status**: Accepted and **built** after independent Step 6 alignment and axiom review returned `PASS` on `06224b662` (PR #3962 comment `8029073694`). `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` are removed from `plugins/ida/agents/ida.md` frontmatter `tools:`; awaits Step 10 full review and post-build live verification.

- **Trigger and `v2.0.1-rc.19` confirmation data**: In `v2.0.1-rc.19` live re-testing (owner's deployment verification notes outside this repository), this decision excluded `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` on **24/24** Claude Ida invocations. Mid-tier Claude twins (**7/7** lookup turns), fast-tier Claude runs that explicitly escalated the twin to mid-tier (**2/2**), and `agy` twins (**7/7**) delegated cleanly to `crew:pauli`. However, **5/5 fast-tier Claude twins** bypassed `crew:pauli` by pivoting to the remaining discovery and listing tools: `pkb_list_documents` in **5/5** lookup runs (20 total calls, including speculative partial-title widening on empty searches in **2/2** empty-search runs) and `pkb_resolve` in **3/5** lookup runs (no record ID supplied; at least 1/3 with a free-text `prompt` argument), alongside `pkb_get_document` calls in **3/5** runs (at least **2/5** alias-guessing). This triggers `"What Would Show This Decision Wrong"` above. Note also that face Ida omitted `model` on **8/12** spawns (**8/9** spawns resolving to fast-tier twins; 1/12 passed fast-tier explicitly, 3/12 escalated to mid-tier; addressed separately by a short-path explicit-model reminder in `plugins/ida/agents/ida.md:35`), while the allowlist must still hold whenever a twin runs on the fast tier.
- **Goal**: Remove the four remaining discovery, listing, and prompt-retrieval grants (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) from `plugins/ida/agents/ida.md` frontmatter `tools:`, retaining strictly named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), non-searching diagnostics (`pkb_status`), and `hearsay_verify_claims`.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` to block discovery and listing bypasses of an existing delegation rule is a mechanism that holds agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).

#### Considered Options

- **Option A: Change nothing** -- Leaves `pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, and `pkb_hydrate` in `plugins/ida/agents/ida.md` frontmatter, where **5/5** fast-tier Claude twins bypassed `crew:pauli` in `v2.0.1-rc.19`.
- **Option B: Clarify or cut existing text only** -- Instructions alone already failed across `v2.0.1-rc.8`, `v2.0.1-rc.16`, `v2.0.1-rc.17`, and `v2.0.1-rc.19` on fast-tier Claude twins.
- **Option C: Remove only `pkb_list_documents` and `pkb_resolve`** -- Leaves sibling listing tool `pkb_list_tasks` and prompt-retrieval tool `pkb_hydrate` (both already flagged in `"What Would Show This Decision Wrong"`) as immediate next pivot targets.
- **Option D: Remove all four remaining discovery, listing, and retrieval grants (`pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, `pkb_hydrate`) (chosen, built)** -- Smallest subtraction matching the observed pivot class and `plugins/ida/agents/ida.md:64`'s `"for reading a record already named, not for searching"` boundary, while preserving named-record reads, `pkb_status`, and `hearsay_verify_claims`.
- **Option E: Also remove named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`) or `pkb_status`** -- Rejected: breaks follow-up reads of supplied record IDs and `plugins/ida/skills/rewrite/SKILL.md:61` personal style guides; `pkb_status` cannot search or list.
- **Option F: Mandate a mid-tier-or-above model for Ida's twin** -- Rejected as out of scope: model-tier cost/budget policy is reserved to the owner, and still leaves stale non-read grants contradicting `plugins/ida/agents/ida.md:64`.

#### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md` frontmatter `tools:` only (previously lines 20-23; no hooks, no `plugins/crew/rules/` changes).
- **Scope**: Enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification and cited failure pattern**: Instructions alone failed across `v2.0.1-rc.8`, `v2.0.1-rc.16`, `v2.0.1-rc.17`, and `v2.0.1-rc.19`; removing `pkb_search` and `pkb_locate` moved **5/5** fast-tier Claude twins to `pkb_list_documents` (**5/5**, 20 calls) and `pkb_resolve` (**3/5**). Deleting four stale frontmatter lines is lighter than hooks or scripts.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

#### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` frontmatter rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin (primary target) and face Ida (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `read` in `build/clients/claude.py:153-193`; `observed` in `v2.0.1-rc.19` `init.tools` (**24/24** Claude Ida invocations).
  - **OpenClaw**: `read` in `build/clients/openclaw.py:96-104`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: `read` in `build/clients/agy.py:239` and `build/agents.py:60,93-108` -- `plugins/ida/agents/ida.agy.yaml` replaces `tools:` before `process_agent_tools_agy` runs, and MCP tools attach unfiltered, so this amendment has **no mechanical effect on `agy`**, where `plugins/ida/agents/ida.md:64` held **7/7** in `v2.0.1-rc.19`.
  - **Prompt hydration hook**: `read` in `plugins/crew/hooks/handlers.py` -- calls over HTTP outside agent `tools:`, so `UserPromptSubmit` hydration is unaffected by removing `mcp__pkb__pkb_hydrate`.
- **Leakage**:
  - **Face Ida (Claude Code / OpenClaw)**: Also loses the four discovery and listing tools (zero functional loss: face Ida never searches or lists, and reads named style guides via retained `pkb_get_document`).
  - **Outside `ida` sessions**: None (`crew:pauli` retains full knowledge-base search, list, resolve, and hydrate access).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Claude Code and OpenClaw.

#### Post-Step-6 Build Checklist (Executed After Step 6 PASS)

- [x] Removed `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` (previously lines 20-23) from `plugins/ida/agents/ida.md`.
- [x] Updated shifted `ida.md` line citations across ADR 0010 (`:57` -> `:53`), ADR 0012 (`:61-67` -> `:57-63`, `:35` -> `:31`), and ADR 0013 (`:29,:31,:35,:61,:63-65,:67` -> `:25,:27,:31,:57,:59-61,:63`); ADR 0011 cites only historical `ida.md:53`.
- [x] Updated this record's current-state summary, `## History`, the three non-blocking Step 6 precision refinements, and `specs/README.md:23`.
- [x] Ran `make lint`, `make test`, and `make build-test`; post-build live verification on fast-tier and mid-tier Claude and `agy` follows pre-release publish.

#### Consequences and What Would Show This Amendment Wrong

- Good, because it closes the remaining non-read discovery/listing bypasses for fast-tier Claude twins while keeping named-record reads, `pkb_status`, and `hearsay_verify_claims` intact.
- Bad, because it has no mechanical effect on `agy`, and a caller supplying only an unresolved title rather than an ID must route through `crew:pauli`.
- **What would show this amendment wrong**: legitimate named-record reads failing when a caller supplies an unresolved title rather than an ID; fast-tier Claude twins continuing to bypass `crew:pauli` by guessing aliases or IDs in `pkb_get_document` (observed in at least **2/5** of the **3/5** `v2.0.1-rc.19` runs calling `pkb_get_document` alongside listing and resolve calls); or `agy` twins searching directly despite `plugins/ida/agents/ida.md:64`.

### 2026-12-25 Proposed Amendment (Restrict Ida's `Agent` Tool Allowlist to Authorized Delegation Targets -- Unbuilt)

**Implementation status**: **Proposed and unbuilt**, pending independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md` step 6) on PR `#3962`. Zero plugin, build, or axiom files are modified in this commit.

#### Trigger, Confirmation Data, and Quoted Current Position

- **Quoted current position (`plugins/ida/agents/ida.md:5-24,35,64-70`)**: all six knowledge-base search, locate, discovery, listing, resolve, and prompt-retrieval grants (`pkb_search`, `pkb_locate`, `pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, `pkb_hydrate`) are removed from `plugins/ida/agents/ida.md` frontmatter `tools:`, retaining named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), `pkb_status`, `hearsay_verify_claims`, and **unrestricted bare `Agent`** (`plugins/ida/agents/ida.md:14`). Line 35 instructs Face Ida never to answer directly and to spawn only her twin (`ida:ida`), plus `ida-telegram:telegram-ida` on Telegram sessions (`plugins/ida-telegram/instructions/instructions.md:3,7`, `specs/enforcement/evidence-contract.md:20`). Lines 64-70 restrict Ida's tools to `"for reading a record already named, not for searching"`, route lookups exclusively to `crew:pauli`, `crew:james`, and `crew:bayard`, and state:
  > `"Once a crew agent returns a grounded answer from the authoritative source -- including a grounded \"nothing found\" stating the targeted queries checked -- accept it and stop rather than sending it back to widen scope or spawning other agents to double-check it."`
- **Earlier attempts**:
  1. Wording fixes `4ca8f8519` (`v2.0.1-rc.8`), `943096fcc` (`v2.0.1-rc.9`), and ADR 0011's routing split `a35276c55` (`v2.0.1-rc.16`: **5/6** fast-tier Claude `pkb_search`, **2/6** `pkb_locate`; `v2.0.1-rc.17`: **5/6** fast-tier Claude `pkb_search`).
  2. ADR 0012 baseline (`6fb994386`, removing `pkb_search` and `pkb_locate`): excluded both tools on **24/24** Claude Ida invocations in `v2.0.1-rc.19`, but **5/5** fast-tier Claude twins pivoted to `pkb_list_documents` and **3/5** to `pkb_resolve`.
  3. ADR 0012 2026-12-24 amendment (`b560f3ee1`, removing `pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, and `pkb_hydrate`): in `v2.0.1-rc.20` Rerun 2 (owner's deployment verification notes outside this repository), achieved **0/7** fast-tier Claude, **0/7** mid-tier Claude, and **0/7** `agy` direct knowledge-base bypasses across **24/24** Claude Ida invocations.
- **`v2.0.1-rc.23` third-stage bypass (`0c4118d6b`; owner's deployment verification notes outside this repository)**: across all 13 mid-tier Claude `ida:ida` invocations, `init.tools` confirmed the exact 17-tool stripped surface (all 6 knowledge-base search and discovery tools excluded). However, in **1/3** empty-search `p4` runs (`p4-r3`), after Twin delegated to `crew:pauli` and Face Ida completed a clean `verify_claims` check, Face Ida spawned Claude Code's built-in `Explore` agent (`Agent(description="noop", subagent_type="Explore", prompt="noop", run_in_background=false)`, fast tier) because `Explore` remained available in `init.agents`. `Explore` inherited the session's MCP tools outside Ida's stripped `tools:` allowlist and ran `pkb_search`, `pkb_locate`, and a widened `pkb_search(..., include_superseded=true)`, and Face Ida omitted all mention of the `Explore` run and its calls from the final reply. (`agy` had **0/3** bypasses on `p4`.)
- **Problem as a class**: Unrestricted bare `Agent` in `plugins/ida/agents/ida.md:14` lets Ida spawn any built-in or non-delegated agent present in `init.agents` (`Explore`, `Plan`, `general-purpose`, etc.) whose tool surface inherits session MCP, filesystem, and shell tools -- defeating ADR 0012's stripped `tools:` boundary in one hop.

#### Goal, Principles, and Classification

- **Goal**: Narrow `plugins/ida/agents/ida.md:14`'s `Agent` grant from unrestricted `Agent` to an explicit allowlist of Ida's authorized delegation targets (`Agent(ida:ida, crew:pauli, crew:james, crew:bayard, ida-telegram:telegram-ida)`) so built-in agents (`Explore`, `Plan`, `general-purpose`, etc.) cannot be spawned to bypass Ida's stripped tool surface, while preserving Face-to-Twin, Twin-to-crew, and Face-to-Telegram delegation with zero axiom edits and zero `agy` regressions.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` in `plugins/ida/agents/ida.md` frontmatter to block subagent-spawning bypasses of existing delegation boundaries is a mechanism holding agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).

#### Considered Options

- **Option A: Change nothing** -- Leaves bare `Agent` in `plugins/ida/agents/ida.md:14`, keeping Claude Code's built-in `Explore`, `Plan`, and `general-purpose` agents in `init.agents`, where Face Ida already bypassed ADR 0012 in `v2.0.1-rc.23` `p4-r3` (running `pkb_search`, `pkb_locate`, and `include_superseded=true` undisclosed).
- **Option B: Clarify or cut existing text in `plugins/ida/agents/ida.md` only** -- Add prose telling Face Ida and Twin not to spawn `Explore` or other built-in agents. Insufficient: `ida.md:35` already forbids Face Ida from acting directly and directs spawning only `ida:ida`, and `ida.md:70` already forbids spawning other agents to double-check a grounded crew answer; Face Ida violated those loaded instructions in `p4-r3`, extending the same failure class where instructions alone failed across `rc.8`, `rc.16`, `rc.17`, and `rc.19`.
- **Option C: Narrow bare `Agent` in `plugins/ida/agents/ida.md:14` `tools:` to `Agent(ida:ida, crew:pauli, crew:james, crew:bayard, ida-telegram:telegram-ida)` (proposed choice, held unbuilt)** -- Smallest subtraction in the exact allowlist ADR 0012 already governs: closes the entire class of built-in and unallowlisted subagent bypasses (`Explore`, `Plan`, `general-purpose`, etc.) in one frontmatter line rather than denylisting `Explore` alone; retains every legitimate Ida and Twin delegation target across `ida`, `crew`, and `ida-telegram` (`crew:worker` is omitted because `ida.md:66-68` delegates only to `crew:pauli`, `crew:james`, and `crew:bayard`, while `crew:james` can invoke `crew:worker`); passes straight through `build/tools.py:219-236` for Claude Code and OpenClaw with zero build-code changes; and is completely overridden by `plugins/ida/agents/ida.agy.yaml` with zero effect on `agy`. Explicitly records two runtime properties marked `inferred` to verify at build time before tagging: (1) Claude Code's parsing of colon-qualified plugin agent names inside `Agent(...)` and tolerance of `ida-telegram:telegram-ida` when `ida-telegram` is not installed (single comma-separated `Agent(...)` entry vs repeated `Agent(...)` entries, confirmed via `claude plugin validate` and live `init.agents`), and (2) whether Claude Code enforces `Agent(...)` scoping on nested `ida:ida` Twin subagents in addition to main-thread `--agent ida:ida` (Face Ida, where `p4-r3` occurred).
- **Option D: Denylist built-in agents via `disallowedTools: Agent(Explore)` (or `Explore`/`Plan`/`general-purpose`) in `plugins/ida/agents/ida.md`, or via deployment `settings.json` `permissions.deny` / environment flags** -- Rejected: (1) denylisting named built-ins is brittle and misses new or other non-delegated agents (`General, never specific`); (2) adding `disallowedTools` to `plugins/ida/agents/ida.md` leaks via `build/agents.py:60` (`merged = {**base_fm, **overlay_fm}`) into `ida-agy`, where `build/tools.py:143-157` strips `(Explore)` and maps bare `Agent` to `invoke_subagent`, `manage_subagents`, and `send_message`, **breaking all `agy` delegation** unless `ida.agy.yaml` or `build/tools.py` is also changed; and (3) deployment `settings.json` or environment flags sit outside the plugin and suppress `Explore` for non-Ida agents (for example `crew:james`).
- **Option E: Add a `PreToolUse` hook blocking non-allowlisted `Agent` `subagent_type` calls** -- Rejected: `.agents/rules/enforcement-changes.md` bans hooks that block by matching mutable agent names, and violates lightest-first and `ida`'s hookless contract (`specs/enforcement/evidence-contract.md:27`).
- **Option F: Split Face Ida and Twin into separate agent definitions (`ida-face.md` with `Agent(ida:ida, ida-telegram:telegram-ida)` and `ida-twin.md` with `Agent(crew:pauli, crew:james, crew:bayard)`)** -- Rejected as premature (`Simple wins`, `Subtract before adding`): duplicates the shared persona across clients and tests without an observed Face-to-`crew:*` bypass or Twin-to-`Explore` failure; revisit only if Face spawns `crew:*` directly or if Twin spawns built-in agents and `Agent(...)` proves main-thread-only.

#### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md:14` frontmatter `tools:` only (zero hooks, zero `plugins/crew/rules/` changes).
- **Scope**: Enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification and cited failure pattern**: Third bypass vector of ADR 0012's established failure class after `pkb_search`/`pkb_locate` (`rc.16`-`rc.17`) and `pkb_list_documents`/`pkb_resolve` (`rc.19`), observed in **1/3** `v2.0.1-rc.23` mid-tier Claude `p4` runs (`p4-r3`) despite `ida.md:35,70`. Narrowing one existing frontmatter line is lighter than hooks, denylists, or splitting personas.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

#### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and no deployment coordinator, thread, or owner rules are modified here.
- **Audience**: Face Ida (`claude --agent ida:ida`, primary target where `p4-r3` occurred) and Ida's twin (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `plugins/ida/agents/ida.md:14` (`read`) -> `build/tools.py:219-236` (`read`: strips `(` to check `base_name == "Agent"` in `build/tool_map.toml:44` and preserves the full `Agent(...)` string verbatim) -> `build/clients/claude.py:181-189` (`read`). Runtime enforcement on main-thread `--agent ida:ida` (Face Ida), colon-qualified plugin names, uninstalled-`ida-telegram` handling, and whether nested `ida:ida` Twin subagents also enforce `Agent(...)` scoping are **`inferred`** and must be verified live at build time (`claude plugin validate` plus live `init.agents` and spawn checks).
  - **OpenClaw**: `build/clients/openclaw.py:96-104` (`read`) calls `process_agent_tools_claude`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: `build/clients/agy.py:239` and `build/agents.py:60,93-108` (`read`): `plugins/ida/agents/ida.agy.yaml` replaces `tools:` completely before `process_agent_tools_agy` runs, so editing `tools:` in `ida.md` has **no mechanical effect on `agy`** (zero leakage or breakage; `agy` remains instruction-governed by `ida.md:35,64-70`, where **0/3** `p4` runs bypassed).
- **Leakage**: None outside `ida` sessions (`crew:james`, `crew:pauli`, and other agents are unaffected). Within `ida`, Face Ida shares the allowlist with Twin (so `crew:pauli`, `crew:james`, and `crew:bayard` stay listed alongside `ida:ida` and `ida-telegram:telegram-ida` on Face, and `ida:ida` and `ida-telegram:telegram-ida` stay listed on Twin -- no wider than current bare `Agent`, and strictly removes built-in `Explore`, `Plan`, `general-purpose`, and all other non-allowlisted agents).
- **Placement**: `plugins/ida/agents/ida.md:14` frontmatter `tools:` is the single canonical allowlist for Claude Code and OpenClaw with zero build changes and zero `agy` impact.

#### Post-Step-6 Build Checklist (Execute Only After Step 6 PASS)

- [ ] Change `- Agent` at `plugins/ida/agents/ida.md:14` to `- Agent(ida:ida, crew:pauli, crew:james, crew:bayard, ida-telegram:telegram-ida)` (adjusting syntax only if Claude Code's validator requires repeated `- Agent(...)` entries rather than one comma-separated entry).
- [ ] Add build-test assertion in `tests/test_build.py` verifying `ida-claude/agents/ida.md` emits the scoped `Agent(...)` allowlist and `ida-agy/agents/ida.md` remains unaffected.
- [ ] Run `make lint`, `make test`, and `make build-test` (including `claude plugin validate` on `ida-claude` and `ida-openclaw`).
- [ ] Live-verify `--agent ida:ida` on Claude Code: confirm `init.agents` excludes `Explore`, `Plan`, and `general-purpose`; confirm Face-to-`ida:ida` Twin, Twin-to-`crew:pauli`/`crew:james`/`crew:bayard`, and (when `ida-telegram` is installed) Face-to-`ida-telegram:telegram-ida` all succeed, and confirm `ida-claude` still loads cleanly when `ida-telegram` is absent; record whether `Agent(...)` also restricts nested Twin subagents.
- [ ] Update ADR 0012's current-state summary, `## History`, and `specs/README.md:23`, and run Step 10 full independent post-build review before merge.

#### Consequences and What Would Show This Amendment Wrong

- Good, because it closes the entire built-in and non-allowlisted agent bypass class (`Explore`, `Plan`, `general-purpose`, etc.) on Face Ida in one frontmatter line with zero build changes, zero hooks, zero axiom edits, and zero `agy` regressions.
- Bad, because it has no mechanical effect on `agy`; if Claude Code ignores `Agent(...)` scoping on nested subagents, Twin stays instruction-governed against built-in agents; adding any future authorized Ida or Twin subagent target requires updating `plugins/ida/agents/ida.md:14`.
- **What would show this amendment wrong**: Claude Code rejecting colon-qualified plugin names or an uninstalled `ida-telegram:telegram-ida` entry in `Agent(...)` (breaking `claude plugin validate` or `ida:ida` startup); legitimate Face-to-Twin, Twin-to-`crew:*`, or Face-to-`ida-telegram:telegram-ida` spawns failing; built-in `Explore`, `Plan`, or `general-purpose` still remaining spawnable by Face Ida; or Ida's twin (or `agy` Ida) spawning built-in agents to bypass `crew:pauli`.

## History

- **2026-12-24**: Proposed after `v2.0.1-rc.16` live runs showed fast-tier Claude twins still calling `pkb_search` (5/6 lookup runs) and `pkb_locate` (2/6 lookup runs) directly despite `4ca8f8519`, `943096fcc`, and `a35276c55`. Left unbuilt pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-24 (Step 6 REVISE answered)**: Independent Step 6 review returned `REVISE` on `8b3d1e24` (decision sound; three factual/completeness defects). Revised in place to (1) reclassify `pkb_hydrate` (prompt-based retrieval briefing) and `pkb_status` (index-freshness diagnostics) accurately and track `pkb_hydrate` alongside `pkb_list_documents`/`pkb_list_tasks` as residual risk, (2) correct pre-`v2.0.1-rc.8` / `v2.0.1-rc.8` release attribution and per-tool `v2.0.1-rc.16` counts while recording `v2.0.1-rc.17` reproduction data, and (3) describe `agy`'s `ida.agy.yaml` replacement path accurately (`build/clients/agy.py:239`, `build/agents.py:60,93-108`) with `build/tools.py:113-114,163-167` noted as the fallback path; also added `tests/test_build.py:1767` to the Claude pass-through citation. Remains held unbuilt pending independent Step 6 re-review.
- **2026-12-24 (Step 6 PASS & built)**: Independent Step 6 re-review of `7aca23276` returned `PASS`, clearing the two-line removal independently. Removed `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, updated `specs/README.md` and shifted `ida.md` line citations, and marked this record `accepted`.
- **2026-12-24 (proposed rule-class amendment, held unbuilt)**: Recorded `v2.0.1-rc.19` live re-test results (ADR 0012 held 24/24 in `init.tools` and mid-tier Claude/`agy` delegated 7/7, but 5/5 fast-tier Claude twins bypassed `crew:pauli` via `pkb_list_documents` 5/5 and `pkb_resolve` 3/5, triggering `"What Would Show This Decision Wrong"`). Proposed removing `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, retaining named-record reads, `pkb_status`, and `hearsay_verify_claims`. Left unbuilt pending independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-24 (Step 6 PASS & amendment built)**: Independent Step 6 alignment and axiom review of `06224b662` returned `PASS` (PR #3962 comment `8029073694`) with three non-blocking precision notes. Removed `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, folded in the three precision refinements (`pkb_get_document` / `pkb_resolve` argument phrasing, `8/12` spawn-model denominator, and complete shifted line-citation list), updated shifted `ida.md` line citations across ADRs 0010, 0012, and 0013 (ADR 0011 cites only historical `ida.md:53`), and updated `specs/README.md:23`. Awaits Step 10 full review and post-build live verification.
- **2026-12-25 (proposed rule-class amendment, held unbuilt)**: Recorded `v2.0.1-rc.20` Rerun 2 confirmation (**0/7** fast-tier Claude, **0/7** mid-tier Claude, **0/7** `agy` direct knowledge-base bypasses across 24/24 Claude Ida invocations) and the `v2.0.1-rc.23` (`0c4118d6b`) `p4-r3` bypass where Face Ida spawned built-in `Explore` to call `pkb_search`, `pkb_locate`, and `pkb_search(..., include_superseded=true)` undisclosed despite the exact 17-tool stripped surface. Proposed Option C: narrow bare `Agent` at `plugins/ida/agents/ida.md:14` to `Agent(ida:ida, crew:pauli, crew:james, crew:bayard, ida-telegram:telegram-ida)` (zero build, hook, axiom, or `agy` changes; colon-qualified parsing, uninstalled `ida-telegram` tolerance, and nested-subagent scoping marked `inferred` for build-time live verification). Held unbuilt pending independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
