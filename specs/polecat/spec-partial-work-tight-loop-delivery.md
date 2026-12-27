---
title: "Partial-work tight-loop delivery contract"
status: ready
---

# Partial-work tight-loop delivery contract

A worker on any surface (isolated worker container, in-session subagent, or agent team) may ship a finished component as a discrete reviewable chunk, decompose the remainder into follow-up tasks, and hand back with terminal status `partial`. The same doctrine covers **refuse-and-attempt**: refusing decisions outside delegated authority or available context while attempting everything else and surfacing the refused decisions.

## Governing invariants

- **Never enters the merge/approval queue:** A `partial` deliverable never triggers escalated approval or auto-merge. On GitHub, `partial` projects to a draft PR, which structurally blocks merge; non-PR surfaces enforce the invariant on the PKB task record alone (`draft` is never a PKB status).
- **Scoped leaf integrity:** Narrows "partial completion is not success" (`do-one-thing` in `plugins/crew/rules/none/do-one-thing.md`) to a single claimed leaf without licensing broken-ship. A worker whose own deliverable is complete releases `done` even when downstream follow-ups (QA, merge, deploy) remain; `partial` is strictly for the worker's own unfinished acceptance items.

## Five-clause discriminator (`partial` vs broken-ship)

A chunk qualifies as `partial` only if all five clauses hold; failing any clause, the worker fixes before shipping or reverts:

1. **Scope seam, not defect seam:** Cut at a named component or feature boundary, reviewable as complete-in-itself rather than through the middle of a broken behaviour.
2. **Clean build, no red test in the diff:** The shipped surface builds clean and passes all tests in the diff from a clean checkout.
3. **Acceptance-criterion coverage partition:** Every acceptance criterion of the shipped chunk resolves to either **verified** (shown by observed evidence, with a test only where the repository's test rules call for one) or **declared-deferred** (named in the task record's `## Deliberately deferred` section with a live follow-up task; containers without PKB access record this in their final output/PR for reconciliation). Any silent **illegal-gap** fails the stop gate. Per `judgment-non-delegable`, enforcement is qualitative (worker self-certification, honesty floor, and reviewer audit) -- never a regex or keyword coverage gate.
4. **No orphan:** Every deferred remainder has a live follow-up continue task linked from `## Deliberately deferred` (or flagged in the final output/PR for reconciliation when the worker has no PKB access); a `partial` without one is a checkpoint failure.
5. **Disclosed:** On PKB-tracked runs with PKB access, the PKB task carries terminal status `partial`, the honesty-register disclosure, verified evidence, and the output URL; containers without PKB access record the same fields in their final output/PR for reconciliation.
