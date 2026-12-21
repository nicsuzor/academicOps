---
title: PR merge preparation
type: template
description: "Crew: ready open pull requests in this repository for merge -- fix to green, consolidate related PRs onto a feature branch, write a reviewer-oriented PR body, and land per branch rules."
tags: [process, pr, release]
---

# PR merge preparation

Readies open pull requests in this repository for merge into the source branch (`dev`) or an explicitly dispatched base branch. See `CONTRIBUTING.md` and `specs/build-and-install.md` for branch roles and required CI checks. Not for `release-please` PRs.

## Steps

1. **Fix to green**: address open review findings and failing CI checks on each constituent PR.
2. **Consolidate**: merge related green PRs into one feature branch (`bundle/<slug>`) targeting the base branch; close each absorbed PR with a link to the consolidated PR. Standalone PRs with no overlap remain standalone.
3. **Describe**: write the PR body following `.github/PULL_REQUEST_TEMPLATE.md` (what it does, how, trade-offs, constituent changes), with zero internal knowledge-base, task, or session identifiers. Mark ready once green.
4. **Land**: after required reviews and checks pass (and any required container check passes), update from the base branch, resolve conflicts, confirm green, and merge per the repository's branch ruleset. Never rebase before approval.

## Exit

The consolidated PR is merged where rules allow, or left ready for the maintainer's approval decision.
