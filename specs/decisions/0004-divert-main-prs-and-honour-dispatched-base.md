# Retire PR Diversion and Dist-Overwrite CI Ahead of Trunk Collapse onto main

## Context and Problem Statement

Maintaining a four-branch lifecycle (`dev` for `release-please.yml`, `beta` for active integration, `dist` rulesets/references, and `main` overwritten with built plugin directories by `scripts/publish-dist-to-main.sh`) forces `nicsuzor/academicOps` to keep `main` locked out of normal development while remaining the GitHub `default_branch` that bare `gh pr create` calls and web UI PRs target. As a class, separating the source trunk from `default_branch` generates recurring target-branch drift (PRs landing on `main` or targeting stale `dev`), forces brittle remediation CI (`.github/workflows/auto-retarget-pr.yml` running `pull_request` diversion plus a 15-minute `schedule` metadata sweep against `main`), and duplicates branch allow-lists across `.github/workflows/{pr-pipeline,lint,pytest,typecheck}.yml`, `.github/workflows/build-extension.yml`, `.github/workflows/publish-release.yml`, and `.github/rulesets/`. How should the repository eliminate PR diversion and distribution-overwrite CI ahead of collapsing active trunk development onto `main`?

### Goal, Principles, and Classification

- **Goal**: Retire `.github/workflows/auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, and `beta`/`dev`/`dist` promotion workflows while targeting `beta` for this cutover PR ahead of collapsing the single source trunk onto `main`.
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (retire diversion cron sweeps, dist-overwrite push scripts, and multi-branch promotion workflows rather than layering more CI guards), `General, never specific` (`categorical-imperative`: eliminate the split-trunk failure class rather than catching stray PRs one by one), and `Current state only`.
- **Classification**: **Rule / Mechanism** -- retires CI workflows (`.github/workflows/auto-retarget-pr.yml`), publish scripts (`scripts/publish-dist-to-main.sh`), and `beta`/`dev`/`dist` promotion wiring, and transitions repo integration rules (`.agents/CORE.md`, `CONTRIBUTING.md`, `.github/copilot-instructions.md`, `.github/rulesets/`) toward a single `main` trunk; alters no universal axiom rules.
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Removes `auto-retarget-pr.yml` (`pull_request` on `main`, `schedule`, `workflow_dispatch`), removes `scripts/publish-dist-to-main.sh` calls from `build-extension.yml:164-168` and `publish-release.yml:210-216`, and retires `dev`/`beta`/`dist` promotion triggers (`release-please.yml:8-10` on `dev`, `dev`/`beta` branch lists in `pr-pipeline.yml`, `lint.yml`, `pytest.yml`, `typecheck.yml`).
  - **Surface**: GitHub Actions workflows (`.github/workflows/`), release/publish scripts (`scripts/publish-dist-to-main.sh`), ruleset docs (`.github/rulesets/`), and repo contributor/agent docs (`.agents/CORE.md`, `CONTRIBUTING.md`, `.github/copilot-instructions.md`).
  - **Scope**: `nicsuzor/academicOps` repository CI and branch governance only; `plugins/` stays branch-agnostic with zero repository branch literals.

## Considered Options

- **Option 1: Change nothing** -- Keep `.github/workflows/auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, `release-please.yml` on `dev`, `build-extension.yml` overwriting `main`, and separate `dev`/`beta`/`dist`/`main` workflow triggers. Continues the four-branch coordination tax, 15-minute `schedule` diversion sweeps, and stale `dev`/`beta` drift.
- **Option 2: Clarify or cut existing documentation text only** -- Update `.agents/CORE.md`, `CONTRIBUTING.md`, and `.github/copilot-instructions.md` without retiring `.github/workflows/auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, or `beta`/`dev`/`dist` promotion workflows. Leaves the split-trunk automation, `main` dist-overwrite script, and promotion workflows running.
- **Option 3: Retire diversion, dist-overwrite, and `beta`/`dev`/`dist` promotion workflows ahead of `main` trunk collapse, targeting `beta` for this PR (chosen)** --
  - Retire `.github/workflows/auto-retarget-pr.yml` and `scripts/publish-dist-to-main.sh` (plus its invocations in `.github/workflows/build-extension.yml:164-168` and `.github/workflows/publish-release.yml:210-216`), and retire `beta`/`dev`/`dist` promotion triggers across `.github/workflows/{release-please,build-extension,pr-pipeline,lint,pytest,typecheck}.yml` and `.github/rulesets/`.
  - Target `beta` for this cutover PR (`gh pr create --base beta`) because `origin/beta` (`0c8bd17e6`) is the active source integration branch until trunk collapse onto `main` completes, preventing premature merges against the pre-collapse `main` dist tree.
  - Keep `plugins/crew/` branch-agnostic with zero hardcoded `academicOps` branch literals.
- **Option 4: Keep `main` as a built-distribution branch and enforce rulesets/App diversion** -- Apply `.github/rulesets/main-requires-review.yml` via repository admin privileges and maintain `auto-retarget-pr.yml` indefinitely. Rejected because collapsing onto `main` removes the underlying split-trunk contradiction rather than hardening workarounds around it.

## Decision Outcome

Chosen option: **Option 3: Retire diversion, dist-overwrite, and `beta`/`dev`/`dist` promotion workflows ahead of `main` trunk collapse, targeting `beta` for this PR**, because retiring `auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, and `beta`/`dev`/`dist` promotion workflows eliminates split-trunk drift and overwrite machinery at the source while safely landing on `beta` before the final collapse onto `main`.

### Delivery, Leakage, and Placement Review

- **Audience**: PR authors, interactive/container agents on `nicsuzor/academicOps`, maintainers running releases, and GitHub Actions workflows.
- **Delivery**:
  - `.github/workflows/auto-retarget-pr.yml` (`read`), `.github/workflows/build-extension.yml:164-168` (`read`), `.github/workflows/publish-release.yml:210-216` (`read`), `.github/workflows/release-please.yml:8-10` (`read`), and `.github/workflows/{pr-pipeline,lint,pytest,typecheck}.yml` (`read`): Executed by GitHub Actions per branch/event triggers (`inferred` from GitHub Actions event evaluation on `default_branch` and target branches). Until trunk collapse updates `main`, live `main` continues executing whatever workflow snapshot was last synced there (`observed` from `scripts/publish-dist-to-main.sh:56-61`).
  - `scripts/publish-dist-to-main.sh` (`read`): Called directly by `.github/workflows/build-extension.yml:168` and `.github/workflows/publish-release.yml:215-216`; retiring script and workflow callers together prevents dangling path errors.
  - `.agents/CORE.md:18` (`read`): Reaches `agy` and OpenClaw via root `AGENTS.md:3` (`read`) and Claude/`agy` sessions via `plugins/crew/hooks/handlers.py:713-724,929-930` (`read`, `observed` in `SessionStart`).
  - `CONTRIBUTING.md:35-37` (`read`) and `.github/copilot-instructions.md:88` (`read`): Read by contributors, agents, and GitHub Copilot (`inferred` for Copilot coding agent ingestion).
- **Leakage**: Zero private endpoints, hosts, or PKB/session/task IDs (`data-boundaries`); all branch/workflow changes remain strictly within `nicsuzor/academicOps` repo config while `plugins/` contains no repo-specific branch names.
- **Placement**: Workflow and script retirements live in `.github/workflows/`, `scripts/`, and `.github/rulesets/`; repo branch guidance lives in `.agents/CORE.md`, `CONTRIBUTING.md`, and `.github/copilot-instructions.md`, never in `plugins/`.

### Consequences

- Good, because retiring `auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, and `beta`/`dev`/`dist` promotion workflows removes ~200+ lines of diversion/sync plumbing and clears the path for one `main` source trunk.
- Good, because landing this cutover PR against `beta` respects the active integration line (`origin/beta`) cleanly before collapsing `beta` onto `main`.
- Bad, because once `scripts/publish-dist-to-main.sh` is retired and trunk collapses onto `main`, consumers that previously installed built plugin directories directly from raw `origin/main` must install from GitHub Release tarballs (`publish-release.yml`) or updated marketplace distribution paths.
- Bad, because live `main` continues running the prior `auto-retarget-pr.yml` workflow until trunk collapse lands on `main`, and this PR must still explicitly pass `--base beta` until that collapse finishes.

### What Would Show This Decision Wrong

- Release or CI workflows (`publish-release.yml`, `build-extension.yml`, `pr-pipeline.yml`) fail trying to invoke deleted `scripts/publish-dist-to-main.sh` or missing `dev`/`beta`/`dist` promotion steps.
- This cutover PR targets `main` instead of `beta` before `main` holds the collapsed source trunk, colliding with `origin/main`'s built distribution tree.
- Stray `auto-retarget-pr.yml` or `dev`/`beta`/`dist` promotion triggers continue executing after trunk collapse onto `main`.

## History

- **2026-12-12 (Prior position, PR #3910)**: Kept `main` as the published-distribution branch overwritten by `scripts/publish-dist-to-main.sh` (`build-extension.yml`, `publish-release.yml`), replaced failing `pull_request_target` runs in `.github/workflows/auto-retarget-pr.yml` with hybrid `pull_request` + 15-minute `schedule` diversion onto `beta`, and aligned `.agents/CORE.md:18`, `CONTRIBUTING.md:35`, `.github/copilot-instructions.md:88`, `plugins/crew/manifest/auto-mode.json:7,12`, and `plugins/crew/skills/dispatch/SKILL.md:25` to honour dispatched base else `beta`. **Evidence that moved it**: Maintaining four branch roles (`dev`/`beta`/`dist`/`main`), `main` distribution overwrites, and a 15-minute cron diversion workflow perpetuated split-trunk complexity better eliminated by retiring `auto-retarget-pr.yml`, `scripts/publish-dist-to-main.sh`, and `beta`/`dev`/`dist` promotion workflows ahead of collapsing onto `main`.
