---
id: trial
title: Trial a capability against its spec
type: template
alias: [aops-wf-trial-critique, aops-wf-blind-proof, aops-wf-decompose-trial, aops-wf-brief-composition-verify]
description: 'Crew: run the thing under test headless and blind, then critique the output against its own specified objectives. Only when the user asks for a trial, proof or demonstration.'
---

## What this step does

The generic half of "test X": run X as it really runs and critique the gap between what it did and what it is for. Pair it with the subject-specific step for X.

## Obligations

1. **Yardstick first**: read X's specified objectives (spec, skill body, criteria) and record where they live. None exists: halt and say so. Pre-commit at least one prediction for an input whose right answer you know, stored where the executor cannot see it.
2. **Run on X's own surface**, headless and isolated, with no coaching and no edits to X. Archive the verbatim prompt and raw output at run time.
3. **Name the artifact**: baseline or iteration N, model, surface, settings, proposal or output.
4. **Critique against the record**: test the output on its face against its stated sources, yardstick, and opening frame, naming each defect against the obligation it breaks (send back unsupported claims rather than re-verifying them yourself; undiscriminated is "undetermined", and nothing is recorded from an absence).
5. **Summarise to a decision**: what the run establishes, what it doesn't, and the smallest choices that would change the next run. A halt or refusal is a result.

Sort findings into defects in X and defects in what X ran on (tools, data, surface), and file each against its own target.

## Blind proof

### What this step does

Proves a capability works when nobody coaches it. Use only when asked to prove or demonstrate something; routine checks don't need it.

### Three roles, never collapsed

1. **Dispatcher** writes the job brief and, separately, locks the acceptance criteria. The criteria never reach the executor.
2. **Executor** gets only the brief: what to do, what's out of bounds, and explicit licence to report inability ("CANNOT ANSWER -- do not guess"). Never criteria, thresholds, expected results, or earlier failed attempts; a leaky brief means restart.
3. **Verifier** (never the executor) grades the actual output against the criteria and states what the executor's prompt did and did not contain.

### Evidence, captured live

Archive verbatim and durably in the PKB (or committed and pushed to GitHub) alongside the observed-trace store's recorded session spans: the executor's received prompt, its raw transcript/trace citations, and the graded verdict with citations. Never rely on container-local paths or interactive `scratch`. Evidence not captured live means re-run, never reconstruct. Label each claim **observed** (checked directly, cited) or **reported** (asserted by another).

### Failure

A FAIL is a result: root-cause it, fix it through the normal task loop, and re-run on a fresh sample; only a fresh-sample PASS closes the proof.

### Contest

If the user challenges it, mark it CONTESTED with their challenge quoted, meet the standard they now set, and rewrite the record with the resolution.

### Record

Lead with a one-minute summary (what was tested, PASS/FAIL per item, gaps); verbatim evidence below.

## Trialling /decompose

### What this step does

The subject half of "test /decompose": names the yardsticks, the carried defects to check, and how the loop closes.

### Yardsticks (pre-existing, never authored for the run)

- `plugins/crew/skills/decompose/SKILL.md`: the SURFACE and DECIDE/DEFER rules, wiring rules and body shape.

Effort is not a parameter on /decompose; depth is decided by what /reify composes. A proposal to fix depth in a table is settled against.

### Carried defects (check each by name)

1. **Parameter tables**: node-count settings ("Max 4 tasks") instead of letting the objective set the shape.
2. **Non-exclusive forks**: SURFACE admits only options where choosing one cancels the other.
3. **Name collisions**: e.g. reusing `seedling`, already bound to research maturity.
4. **Hard blocks that should be soft**: a probe whose absence makes work less informed, not impossible, is `soft_depends_on`.
5. **Dead-end judgment nodes**: judgment-only work must be wired to a follow-up node or owner.

### Loop

Two blind runs per iteration (one cannot separate a wording change from variance). When driven from an interactive session, keep the working prompt and prior output only in that interactive container's own `scratch` space outside the PKB and the executor's workspace (never pass a `scratch` path to a polecat or rely on container-local files across runs). Check the outputs on their face against the yardstick and carried defects (send back unsupported claims rather than re-verifying them yourself). Record what the runs produced, each carried defect cleared or reproduced, on the run's PKB task; whether to iterate is decided from that record.

## Checking /reify task composition

### What this step does

Tests whether a cold `/reify` run actually composes what its instructions say, on real asks: the smallest task that serves the ask, with no steps beyond what is specified. Template tier resolution is `workflow-library`'s and out of scope.

### Rules

- **Real asks only**: Each case's ask is a real one from the observed-trace store, chosen fresh each run; a shape with no recorded ask is a gap, never invented.
- **Criteria locked first**: Fix each case's pass criteria before reading the composed body.
- **Evaluator is not the composer**; verdicts (PASS / FAIL) quote the composed body.
- **Remedies are proved by re-running** the failing case cleanly; one not re-run is proposed, not fixed.

### Cases

1. **No cut**: a self-contained ask yields one task, no children, no added test, review or sign-off steps, criteria stating the goal not the method.
2. **Genuine fork**: an ask whose next steps hang on a probe yields the probe first, without pre-briefing both branches.
3. **Real boundary**: an ask crossing an external-audience, unruled-merge or unbounded-cost boundary records it; one that crosses none gets no approval hold.
4. **Dead premise**: an ask resting on something that no longer exists halts with the dead premise recorded, never a guessed brief.
5. **Worker reach**: a body for a polecat worker references zero interactive `scratch` or container-local paths and sets `## Output` strictly to GitHub (a pushed branch or PR) or the PKB (a PKB note or the task `## Report`), bounded to privileges the composed workflow grants.

### Report

A table: case, shape, verdict, quoted receipt. File each confirmed failure against the instruction or template it implicates.
