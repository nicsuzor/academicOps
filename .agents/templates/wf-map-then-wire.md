---
title: Map then wire
type: template
description: "Crew (interactive): bring one framework capability into the plugins at a time -- agree it on the architecture map, wire it in code, and verify it live."
tags: [workflow, framework, hooks, plugin-map, incremental-rollout]
---

# Map then wire

Brings one capability at a time into the framework during an incremental rollout: agree it on the map, wire it, and prove it live. One feature per pass; not for batch work.

## The loop

1. **Ground truth**: read the governing specs and the architecture map, then inspect `git diff` on the map against its last commit before interpreting it.
2. **Pick one feature**: use the user's named feature, or propose exactly one with a one-sentence reason and wait for selection.
3. **Draw it, then halt**: place it on the map (never a chat table) and iterate on mark-ups, re-diffing each round.
4. **Wire it**: move the feature into its owning plugin. For a hook, check both the event in `plugins/crew/manifest/hooks.json` and, for a new event, its entry in `CANONICAL_EVENTS` in `lib/hooks/dispatch.py`; either missing half leaves the hook silently dead.
5. **Build and install**: run `make build install` (or the target deployment's local install command).
6. **Test live together**: state the expected observation before restarting. A hook is done only when its effect is observed live in the right context.
7. **Close**: update the map's provenance line to the grounding commit, verify every touched element's stroke style matches built state, and record what landed.

## What the map carries

Design only: no notes, open boxes, or legends. Boxes carry rules; edges carry what travels and where it lands. Outline encodes lifecycle: solid is live, dashed is built but inactive or broken, dotted is proposed; retired elements are removed. Every stroke is a claim about build state checked at a named ref. Edit only through the diagram tooling; git history is the only versioning.
