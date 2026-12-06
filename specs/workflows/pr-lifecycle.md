---
title: Pull Request Lifecycle and Consolidated Feature-Branch Workflow
type: spec
status: ready
tier: workflow
---

# Pull Request Lifecycle

Delivers related changes as one consolidated pull request on a shared feature branch (`bundle/*` or `feat/*`) rather than isolated per-task PRs, with every constituent diff reviewed before integration and the combined diff reviewed after maintainer approval and rebase.

## Consolidation and donor-PR closure

- **Constituent integration**: a `polecat/*` branch belonging to a shared theme or batch merges into `bundle/<slug>` without waiting for maintainer approval once local checks and a three-lens diff review (strategic fit, rule compliance, quality) return `PASS`.
- **Donor-PR closure**: absorbing an open standalone PR into `bundle/<slug>` closes the superseded donor PR in the same step with a comment linking to the consolidated PR--at most one open PR exists per change. Unreviewed donor PRs that fail compliance screening are excluded and closed with findings.
- **Standalone PRs**: zero-overlap single-task changes or authorized hotfixes open directly against the base branch and require a three-lens diff review before being marked ready. Automated release PRs (e.g., `release-please`) are exempt from consolidation and agent merges.

## Pre-approval vs post-approval review

- **Pre-approval (consolidated `bundle/*` PR)**: runs a description-only compliance check (`## RBG Review: PASS | REVISE | FAIL`) verifying summary, approach, constituent receipts, donor closure, and data boundaries--without re-running a line-by-line diff review or rebasing before approval. Ready PRs are walked through with the maintainer strictly one at a time.
- **Post-approval landing**: after maintainer approval, rebase `bundle/*` onto the base branch, resolve conflicts, and run the full three-lens diff review across the combined diff against base (`## Strategic Review` and `## RBG Review`). Merge and delete the branch once checks pass and zero active `CHANGES_REQUESTED` reviews exist; halt on `FAIL` or scope-altering `REVISE`.
- **Risk-tier authority**: maintainer-gated branches (including `academicOps` `dev` and public/collaborative repos) require maintainer approval before landing; solo private repos with authorized autonomous merge may merge low-risk PRs directly once CI and three-lens diff review pass.

## Shared PR description and boundary contract

Every PR follows [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md): `Summary`, `Posture`, `Alignment`, `Approach`, `Risk & blast radius`, `Sequencing` (optional), and `Verification`. Consolidated `bundle/*` PRs include a constituent review-receipt table listing each merged `polecat/*` branch, closed donor PR number, scope, and diff verdict. All PR titles, descriptions, commits, and comments on public or external repositories must obey `data-boundaries` (zero PKB/task/session IDs, private hostnames, or deployment-only persona names).
