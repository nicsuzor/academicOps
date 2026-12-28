# Assemble Constructed Workflows Strictly From Template Files

## Context and Problem Statement

A seven-day audit of 72 constructed workflows found none clean. Nearly all carried instructions no template supplied, most lifted rules from ordinary knowledge-base notes, over a third hit broken template lookups, and in about a fifth an agent other than the workflow organiser had composed the workflow itself. How should constructed workflows stay assembled from real templates on every surface?

## Considered Options

- **Change nothing.**
- **Tighten the composing instructions only**: leaves the broken lookup and routing that caused part of the drift.
- **Add hooks that reject task bodies not matching a template**: means parsing prose to judge it, and repairs none of the causes.
- **One composer, one workflow store, and repaired lookups** (chosen).

## Decision Outcome

- Only `bayard` composes, using `/reify`, and only from `type: workflow` records in the one configured workflow store. The universal records ship as seed files in `plugins/crew/skills/library/workflows/`, which a deployment loads into that store. There are no project-local workflow directories.
- Other agents and surfaces capture the ask and leave the steps to `bayard`.
- How a qualitative judgment is reached is stated in one review template. Personas and other templates name no particular review skill, so a better one can take its place (owner's direction, 2026-12-23).

### Consequences

- Good, because the source of every step in a composed workflow can be checked.
- Bad, because work that no template covers appears as one uncovered step until someone writes the template.
