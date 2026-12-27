---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# State Jobs and Safeguards Rather Than One Tool Where Equivalent Tools Are Available

## Context and Problem Statement

Framework instructions, Claude Code auto-mode permission entries, and repository failure rules routinely named a single tool (`gh`, `git`, or an MCP server) where two or more authorized tools perform the same job, and phrased anti-workaround rules so broadly (for example, tightening after credential-borrowing incidents in `#3429` / PR `#3789`) that switching to another adequate tool under the same authority, identity, and safeguards read as a prohibited workaround. After a GitHub plugin disconnected, a worker finished with `gh`, and a verification check objected under the failure axioms, the owner ruled verbatim on 2026-12-25 ([nicsuzor/academicOps#3972](https://github.com/nicsuzor/academicOps/issues/3972)):

> "Agents are allowed to use gh. The prohibition on workarounds should block things like writing a custom python script to do what a tool should do, but our instructions should also never require agents to only use one specific tool if two options (or three: GitHub mcp, git cli, gh cli) are available. They're not technically workarounds, that's probably just badly drafted instructions."

How should `academicOps` instructions, auto-mode permission prose, and repository rules distinguish equivalent tool choice from genuine workarounds without weakening access boundaries, credential isolation, single-write-path integrity, or broken-tool reporting?

### Goal, Principles, and Classification

- **Goal**: State the required job, outcome, and safeguards rather than mandating one tool across non-axiom `academicOps` instructions, Claude auto-mode entries, and `.agents/rules/enforcement-changes.md` wherever equivalent tools operate under the same authority, identity, and safeguards, while keeping prohibitions on custom substitute scripts, guard bypasses, borrowed credentials, silent local/cached fallbacks, and single-write-path violations.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- updates `.agents/rules/enforcement-changes.md` and `plugins/crew/manifest/auto-mode.json` alongside non-axiom skills and startup files, with zero hooks or mechanical registries (`.agents/rules/enforcement-changes.md`) and zero direct edits to universal axioms under `plugins/crew/rules/` (`#3972` reserved axiom edits to the owner; [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) later settled the universal axioms separately).

## Considered Options

- **Option 1: Change nothing** -- Leaves single-tool permission prose, single-command skill instructions, and over-broad fallback bans contradicting the owner's 2026-12-25 ruling.
- **Option 2: Clarify and cut single-tool and over-broad fallback wording across non-axiom `academicOps` files in place, leaving universal axioms to owner-authorized revision (chosen)** -- Aligns repo rules, startup files, `auto-mode.json`, and skills immediately without mechanical checks, and narrows `#3847` so `plugins/tools/skills/craft/SKILL.md` bars genuine workarounds rather than equivalent routes.
- **Option 3: Edit universal axioms under `plugins/crew/rules/` without explicit owner authorization** -- Barred by `#3972` limits (`the owner revises axiom text`); subsequently addressed on 2026-12-27 by owner-authorized [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md), which removed `fail-fast.md` and simplified `halt-on-failure.md` and `exercise-authority.md` instead of adding an exception clause.
- **Option 4: Add a mechanical tool-equivalence registry or hook** -- Rejected under `Simple wins`, `Agents judge; mechanisms deliver`, `.agents/rules/enforcement-changes.md`, and `#3972` limits.

## Decision Outcome

Chosen option: **Option 2**.

### Governing Tool-Selection Rules

1. **State the job and safeguards**: Instructions state the required job, outcome, and safeguards -- never one required tool where two or more available tools perform that job.
2. **Named tools are examples unless a reason is stated**: A tool or command named in an instruction is an example unless the text states a concrete boundary reason (trust-boundary isolation, single write path for integrity or keys, or a capability alternatives lack).
3. **Equivalent tools are normal tool selection**: Using another available, adequate tool under the same authority, identity, and safeguards is normal tool selection rather than a workaround or fallback -- including after a first tool fails or disconnects.
4. **Genuine workarounds remain barred**: Writing or running a custom script to stand in for a tool, passing bypass flags or swallowing errors (`--no-verify`, `--force`, `--override`, `--skip`, `|| true`, `2>/dev/null` on checks) past a hook, test, or guard refusal, borrowing another credential or identity (`#3429`), silently falling back to local files, caches, or assumptions, and writing outside a justified single write path remain prohibited.
5. **Unchanged reporting and grant boundaries**: Identical authority, identity, and `data-boundaries` rules govern whichever equivalent tool runs; broken or disconnected tools or MCP servers are still reported and fixed or tracked to done (`#3789`); tool allowlists (`tools:`) and justified single write paths (such as `phoenix/SKILL.md` barring incomplete local `.jsonl` logs) stay intact.
6. **Knowledge-base CLI edge case**: The 2026-12-25 ruling's examples (`git`, `gh`, GitHub MCP) do not settle whether a command-line client for the personal knowledge base qualifies when its MCP server is down; under the general rule it would qualify only if it hits the same authoritative store under the same identity and safeguards with the switch disclosed (never raw local file reads/edits or cached assumptions).

### Non-Axiom Files Aligned on `dev` and Supersession of Reserved Axiom Note

- **Permission and repository rules**: `plugins/crew/manifest/auto-mode.json` (`Routine Git Commit & Push` and `Internal-Org PR Lifecycle` cover `git`, `gh`, and GitHub MCP while preserving `data-boundaries`, `--no-verify`, protected-branch, and no-self-approval limits; public-repo scrub was already tool-agnostic in `plugins/crew/rules/soft_deny/data-boundaries.md` since `5f3d8bfa9`), `.agents/rules/enforcement-changes.md`, `AGENTS.md`, `SURFACE-INIT.md`, and `.github/copilot-instructions.md`.
- **Skills and issue `#3847`**: `plugins/tools/skills/new-project/instructions/init.md` (repo creation and label provisioning by job), `plugins/crew/skills/dump/SKILL.md` (illustrative remote-push verification), `plugins/tools/skills/phoenix/SKILL.md` and `resources/span-store.md` (authorized trace-store client while retaining the local `.jsonl` ban for source integrity), and `#3847` narrowed away from single-route bans.
- **Universal axioms settled by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)**: This record's original reserved single-sentence axiom exception (`"Another available tool that does the same job under the same authority and safeguards is not a workaround or fallback."`) was superseded on 2026-12-27 by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md), which deleted `fail-fast.md`, moved and shortened `plugins/crew/rules/none/halt-on-failure.md` to check/guard/permission refusals, updated `plugins/crew/rules/allow/exercise-authority.md`, and added `plugins/crew/rules/none/check-before-retrying-writes.md`. Note that `AGENTS.md`, `SURFACE-INIT.md`, and `.github/copilot-instructions.md` still carry pre-ADR-0022 `"Fail-Fast"` / `"halt-on-failure"` summaries alongside this record's equivalent-tools clause (catalogued for follow-on alignment in ADR 0022).

### Delivery, Leakage, and Placement

- **Audience**: Contributors and agents in `academicOps`, Claude Code sessions loading `dist/crew-claude/auto-mode.json`, non-plugin surfaces pasted from `SURFACE-INIT.md`, and callers of `/dump`, `new-project`, and `phoenix` across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery**: `.agents/rules/enforcement-changes.md` (`always_on`, linked from `SessionStart`-injected `.agents/CORE.md`, `read`/`observed`), `AGENTS.md` (ingested natively on `agy`/OpenClaw, `observed`), `.github/copilot-instructions.md` (`read`; runtime `inferred`), `SURFACE-INIT.md` (manual paste, `inferred`), `plugins/crew/manifest/auto-mode.json` compiled into `dist/crew-claude/auto-mode.json` (`read`: `build/clients/claude.py`; active after `managed-settings.d/` refresh, `inferred`), and skills built into `dist/{crew,tools}-{claude,agy,openclaw}` (`read`; loaded on invocation, `inferred`).
- **Leakage**: None outside each edited file's existing audience.
- **Placement**: Editing each disagreeing non-axiom file in place reaches every affected surface without duplication, complemented universally by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) under `plugins/crew/rules/`. Downstream deployment repositories with their own `auto-mode.json` copies or repo rules require separate alignment in those repositories.

### Consequences

- Good, because repo rules, startup docs, Claude auto-mode allowlists, and skills permit equivalent authorized tools (`git`, `gh`, GitHub MCP) while keeping custom substitute scripts, guard bypasses, borrowed credentials, and silent local/cached fallbacks prohibited.
- Bad, because equivalent-tool adequacy remains an agent and reviewer judgment rather than a mechanical check, and external deployment repositories plus pasted `SURFACE-INIT.md` surfaces must be refreshed separately.
- **What would show this decision wrong**: Agents using an alternative tool to bypass a guard refusal, borrow another credential (`#3429`), write outside a required single write path, silently fall back to local `.jsonl` files or custom scripts, or drop broken-tool reporting and fault tracking.

## History

- **2026-12-25**: Proposed and built across 9 non-axiom repository files for `#3972` after Step 6 `PASS` (`6c7f07e3c`), narrowing `#3847` and recording a reserved single-sentence axiom clarification for the owner.
- **2026-12-27**: Reserved axiom-clarification proposal superseded by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) (`fd6a1ec58`), which removed `fail-fast.md` and simplified failure axioms without exception clauses; non-axiom equivalent-tool rules from this record remain in force.
