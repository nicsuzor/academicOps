---
name: strategic-review
description: Modular multi-agent dialectical review of any artifact (specification, design, plan, document, PR). Calibrates proportionality, altitude, and applicable standards upfront, dispatches the specialist lenses selected by the composed workflow, directs serialized self-fixes when authorized, drives dialectical deliberation when warranted, and reconciles valid in-jurisdiction findings into PASS, REVISE, or FAIL at the workflow-specified destination.
---

# Strategic Review

Coordinate modular multi-agent dialectical review under a review coordinator across the specialist lenses specified by the composed workflow and reconcile valid in-jurisdiction findings into one verdict (`PASS`, `REVISE`, or `FAIL`).

## Inputs

- **Artifact**: File path, PKB note ID, inline text, design proposal, specification, or PR reference (`owner/repo#N`).
- **Workflow parameters** (optional): Coordinator role, specialist lenses, and verdict destination as specified by the composed workflow.
- **Flags** (optional): `comment` (publish findings to the workflow-specified destination), `fix` (apply minor fixes directly). Without flags, review is advisory.

## Review Process

### 1. Coordinator Calibration

Before dispatching reviewers, load the artifact, its originating request, and any user-set standard, specification, or acceptance criteria. Determine destination visibility (public or private) and calibrate:

- **Proportionality**: Match review depth, round budget, primary-material scope, and capability tier to risk, blast radius, and defeasibility:
  - _High-stakes / architectural_: Multi-round dialectical cross-examination and primary-source verification on empirical, code, or citation claims at `flagship` capability.
  - _Low-stakes / routine / defeasible_: Fast single-pass check at `mid-tier` capability.
- **Contextual standard & altitude**: Apply any standard of proof or evaluation bar set by the user; otherwise adopt one reasonable and appropriate in all the circumstances for the artifact's purpose, audience, and stakes (never applying task-handback checklists to non-task artifacts, and never substituting rigid genre lookup tables or arbitrary numeric cutoffs/proxies for qualitative judgment).
- **Warranted branches**: Dispatch only the specialist lenses selected by the composed workflow for the artifact and circumstances.

### 2. Parallel Specialist Dispatch

Dispatch the specialist lenses selected by the composed workflow concurrently in one turn as separate invocations using a shared briefing (originating request, calibrated contextual standard, and explicit requirements before the artifact or diff), awaiting all child runs before handing back once when the review's stopping point is met. Specialist lenses when selected by the composed workflow include:

- **Rule compliance**: Axiom, rule, authority, and enforcement-pyramid compliance, checking that fixes and rules abstract upwards to the highest class within intended cases and sessions (fixing what should have prevented any fault) rather than patching the instance.
- **Strategic fit**: Core premise, strategic direction, and knowledge-base congruence (briefed independently as configured by the workflow).
- **Quality**: Qualitative excellence and audience resonance across live rendered outputs (evaluating qualitative standards directly with reasons; never linters, functional QA, or fake numeric proxies).

Every reviewer judges proportion within its lens: whether the artifact builds more machinery than needed, whether each requested change justifies its cost, and whether discretionary design, structure, or phrasing choices within the author's remit are reasonable (bounded-reasonableness deference protects choices that are not clearly wrong). Where defects are clearly fixable without ambiguity, reviewers with write permissions and no conflicting instruction restriction apply and commit the fixes in place directly (`fix(review): <description>`), itemizing applied fixes; reviewers who cannot edit directly (read-only instructions, missing write permissions, or parallel read-only dispatch) suggest the exact fix for the coordinator or fix pass to apply.

### 3. Dialectical Deliberation _(Proportional to Stakes)_

- **Fast path**: For single-pass checks with no fatal blockers or cross-lens contradictions, proceed directly to reconciliation.
- **Dialectical rounds**:
  - Screen jurisdiction and standards: reject reviewer findings that act outside jurisdiction, police layout or phrasing preferences within reasonable authorial discretion, demand fake numeric proxies for qualitative judgment, or impose a standard of proof inappropriate in the circumstances.
  - Verify warrants on the record: documentation (`README.md`, knowledge notes) proves only what the text says, not live working state (require completed verification evidence or quoted live state, else mark an open question); cited PRs or code are authoritative only if shown current and backed by a specification or decision record.
  - When valid in-jurisdiction findings clash (e.g. compliance vs. strategic parsimony), cross-examine reviewers directly with sourced reasons to force defense, concession, or synthesis without softening tension; intervene immediately on altitude drift.

### 4. Reconcile Findings

Compile calibration (chosen tier, rounds, contextual standard, target altitude), itemized self-fixes, suggested fixes, required changes, and reconciled findings (using the synthesis table when publishing Markdown):

| Reviewer | Issue | Feedback | Verdict / Disposition |
| - | - | - | - |

- Collapse concordant findings across reviewers while preserving each reviewer's verdict; where they differ, state the adopted disposition and why (recording reasons whenever an out-of-jurisdiction, taste-loop, fake-proxy, or wrong-standard finding is struck). When strategic congruence is evaluated, keep its verdict distinct even when concordant.
- Do not issue `REVISE` solely for unambiguous items already resolved cleanly in place, nor bounce exact deterministic fixes back when the reviewer or coordinator has permission and compliant instructions to commit them directly, nor over mere phrasing preferences.
- **Overall verdict**: Any valid substantive specialist `FAIL` within jurisdiction forces `FAIL` (never downgrade or soften a valid substantive in-jurisdiction `FAIL`). Any remaining material `REVISE` forces `REVISE`. Otherwise `PASS`.

### 5. Action and Reporting

- **Internal agent-to-agent messages**: Send briefings, cross-examinations, and review handbacks covering calibration, applied/suggested fixes, required changes, reconciled findings, and overall verdict. Treat any guard or harness refusal as a verbatim halt -- never bypass via alternate channels.
- **Published / user-facing outputs**: When publishing findings (`comment`) or delivering user-facing outputs, use structured Markdown (`### Reviewer Self-Fixes Applied`, `### Suggested Fixes`, `### Required Changes`, and the synthesis table) at the destination specified by the composed workflow.
- **`comment` / `fix`**: Verify `data-boundaries` against destination visibility before publishing findings or pushing commits (scrubbing private PKB IDs and PII on public surfaces while keeping internal IDs authorized in private task records and direct user replies; `fix` applies straightforward mechanical remedies).
- Record the final verdict and evidence at the destination specified by the composed workflow.
