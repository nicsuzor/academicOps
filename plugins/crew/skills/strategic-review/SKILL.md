---
name: strategic-review
description: Modular multi-agent dialectical review of any artifact (specification, design, plan, document, PR). Calibrates proportionality, altitude, and applicable standards upfront, dispatches specialist lenses, directs serialized self-fixes when authorized, drives dialectical deliberation when warranted, and reconciles valid in-jurisdiction findings into PASS, REVISE, or FAIL.
---

# Strategic Review

Coordinate modular multi-agent dialectical review across specialist lenses and reconcile valid in-jurisdiction findings into one verdict (`PASS`, `REVISE`, or `FAIL`).

## Inputs

- **Artifact**: File path, PKB note ID, inline text, design proposal, specification, or PR reference (`owner/repo#N`).
- **Workflow parameters** (optional): Coordinator role, specialist lenses, and verdict destination.
- **Flags** (optional): `comment` (publish findings to the workflow-specified destination), `fix` (apply minor fixes directly). Without flags, review is advisory.

## Review Process

### 1. Coordinator Calibration

Before dispatching reviewers, load the artifact, the user's verbatim ask, and any user-set standard, specification, or acceptance criteria. Determine destination visibility (public or private) and calibrate:

- **Proportionality**: Match review depth, round budget, primary-material scope, and capability tier to risk, blast radius, and defeasibility:
  - _High-stakes / architectural_: Multi-round dialectical cross-examination and primary-source verification on empirical, code, or citation claims at `flagship` capability.
  - _Low-stakes / routine / defeasible_: Fast single-pass check at `mid-tier` capability.
- **Contextual standard & altitude**: Apply any standard of proof or evaluation bar set by the user; otherwise adopt one reasonable and appropriate in all the circumstances for the artifact's purpose, audience, and stakes (never applying task-handback checklists to non-task artifacts, and never substituting rigid genre lookup tables or arbitrary numeric cutoffs/proxies for qualitative judgment).
- **Warranted branches**: Dispatch only the specialist lenses warranted by the artifact and circumstances.

### 2. Parallel Specialist Dispatch

Read [references/lenses.md](references/lenses.md) for lens-specific checks and output contracts. Dispatch the selected lenses concurrently in one turn as separate invocations, giving every lens in every round the same shared briefing before the artifact or diff: the user's verbatim words, a scope baseline (the smallest proportionate remedy for the ask's class, stated from the ask alone), the calibrated contextual standard, and explicit requirements. Any option or revision larger than the baseline must name the words in the ask that require the extra, or the review returns `REVISE`. Await all child runs before handing back once. Specialist lenses include:

- **Rule compliance (`wf-rbg`)**: Axiom, rule, and authority compliance.
- **Strategic fit**: Core premise, strategic direction, and knowledge-base congruence.
- **Fact check**: Factual, empirical, and citation claims checked against their primary sources (skip for pure judgment or style).
- **Quality**: Qualitative excellence and audience resonance across live rendered outputs (evaluating qualitative standards directly with reasons; never linters, functional QA, or fake numeric proxies).

- **Proportionality & bounded deference**: Every reviewer judges whether the artifact builds unnecessary machinery, whether each requested change justifies its cost, and whether discretionary choices within authorial remit are reasonable (not clearly wrong).
- **Question failing instructions on repeated breaches**: When auditing repeated rule breaches, evaluate whether unclear, buried, or conflicting instructions caused the breach.
- **Fix in place**: Where defects are clearly fixable without ambiguity, write-permitted reviewers with no conflicting restriction apply and commit fixes directly (`fix(review): <description>`) and itemize them; read-only reviewers say what is wrong.

### 3. Dialectical Deliberation _(Proportional to Stakes)_

- **Fast path**: For single-pass checks with no fatal blockers or cross-lens contradictions, proceed directly to reconciliation.
- **Dialectical rounds**:
  - Screen jurisdiction and standards: reject reviewer findings that act outside jurisdiction, police layout or phrasing preferences within reasonable authorial discretion, demand fake numeric proxies for qualitative judgment, or impose a standard of proof inappropriate in the circumstances.
  - Verify warrants on the record: documentation (`README.md`, knowledge notes) proves only what the text says, not live working state (require completed verification evidence or quoted live state, else mark an open question); cited PRs or code are authoritative only if shown current and backed by a specification or decision record.
  - When valid in-jurisdiction findings clash (e.g. compliance vs. strategic parsimony), cross-examine reviewers directly with sourced reasons to force defense, concession, or synthesis without softening tension; intervene immediately on altitude drift.

### 4. Reconcile Findings

Compile calibration (chosen tier, rounds, contextual standard, target altitude), itemized self-fixes, defects, and reconciled findings (using the synthesis table when publishing Markdown):

| Reviewer | Issue | Feedback | Verdict / Disposition |
| - | - | - | - |

- Collapse concordant findings across reviewers while preserving each reviewer's verdict; where they differ, state the adopted disposition and why (recording reasons whenever an out-of-jurisdiction, taste-loop, fake-proxy, or wrong-standard finding is struck). When strategic congruence is evaluated, keep its verdict distinct even when concordant.
- Do not issue `REVISE` solely for unambiguous items already resolved cleanly in place, nor bounce exact deterministic fixes back when the reviewer or coordinator has permission and compliant instructions to commit them directly, nor over mere phrasing preferences.
- **Overall verdict**: Any valid substantive specialist `FAIL` within jurisdiction forces `FAIL` (never downgrade or soften a valid substantive in-jurisdiction `FAIL`). Any remaining material `REVISE` forces `REVISE`. Otherwise `PASS`.

### 5. Action and Reporting

- **Internal agent-to-agent messages**: Send briefings, cross-examinations, and review handbacks covering calibration, applied fixes, defects, reconciled findings, and overall verdict. Treat any guard or harness refusal as a verbatim halt -- never bypass via alternate channels.
- **Published / user-facing outputs**: When publishing findings (`comment`) or delivering user-facing outputs, record the final verdict, evidence, self-fixes, defects, and synthesis table in Markdown at the target destination, scrubbing private PKB IDs and PII on public surfaces.
