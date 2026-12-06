---
title: Drawing PKB graphs in Excalidraw (tools:diagram)
status: ready
---

# Drawing PKB graphs in Excalidraw

Cross-repo contract governing how `tools:diagram` renders a PKB graph selection as a layered Excalidraw map that a person can read without clicking, hand-edit, and reconcile with the graph.

## Division of labour

- **`mem`** (`pkb excalidraw export`/`diff`/`sync`, `nicsuzor/mem` `specs/graph-visualisation-export.md` and `specs/excalidraw-tooling.md`): owns closure/trace selection over `contributes_to`, truncation flag, node/edge data (`weight_valid`, `layer`, feeder/onward/outside counts), edit-preserving merge, presentation-edit route, element primitives, overlap/crossing audits, and PNG/SVG rendering.
- **`tools:diagram`** (this spec): owns layout, visual encoding, weight-to-width scale, legend, headings, badges, and titles.
- **`overwhelm-dashboard`** (`nicsuzor/overwhelm-dashboard` `specs/view-force-layered.md`): adopts the kind encoding and weight-to-width scale below; this spec is canonical where they diverge.

## Procedure and layout invariants

- **Projection only, zero diff:** Start from `mem`'s closure or trace selection (stop and report if truncated). Edit managed elements (`customData.pkb`) in place preserving `id`s; apply display changes and added annotations through `mem`'s presentation route. Run `mem`'s diff before handover -- any diff is a failure. Never mutate parentage, weights, or status during drawing, never parse body prose for state/weight, and never rank futures by path products. On merge redraws, lay out only new cards and preserve user positions, sizes, and unmanaged elements.
- **Layout and legibility:** Place cards left-to-right in `mem`'s configured layer columns with column headings and counts; place `guard` nodes in a separate labelled band. Pass `mem`'s zero-overlap and zero-arrow-crossing audits. Keep aspect ratio `1:1`–`2.5:1` with `title_size * min(1366 / width, 768 / height) >= 9` and legible 2× PNG output. Omit tags on cards (layer-prefix titles may be trimmed via the presentation route only when both column and encoding show the layer). Trace-into scenes order direct contributors by weight descending (ties by id, invalid last) and carry a title with focus node, direction, and export date.

## Canonical encoding and badges

- **Weight-to-width scale (`contributes_to` arrows, 100% zoom units):** `>= 0.95` → `8` (certain), `0.80–<0.95` → `6` (probable), `0.65–<0.80` → `4.5` (expected), `0.40–<0.65` → `3` (fifty-fifty), `0.20–<0.40` → `2` (uncertain), `0.05–<0.20` → `1.25` (improbable), `< 0.05` → `0.75` muted (impossible). Each arrow carries its verbal term label; `weight_valid: false` draws dashed, width `2`, warning colour, labelled `<term>?`.
- **Kind encoding (distinct shape + fill + pattern, legible in greyscale):** `work` sharp rect / none / none; `channel` rounded rect / info / hachure; `stakeholder` ellipse / info / hachure; `audience` ellipse / success / cross-hatch; `resource` rounded rect / success / solid; `future` diamond / emphasis / solid; `goal` ellipse / emphasis / solid; `guard` sharp rect / muted / cross-hatch. Unmapped layers use rounded rect / no fill + layer badge.
- **State, merge, and gap badges:** State uses border + badge (`ready`: solid/none; `inbox`: dashed/`inbox`; `done`: muted + reduced opacity/`done`; other: solid + status badge). Merge markers add `new`, `no longer in graph selection` (muted, not removed), and kind+state badges on user-overridden cards. Gap markers add `no feeders` (outside `work`/`guard`), `no onward path` (before `goal`, excluding `guard`), and `+n outside` (suppressing gap badges). An on-canvas legend explains terms, kinds, and badges alongside a badge-count summary.
- **Handover report:** Report canvas/PNG/SVG paths, empty diff, zero overlap/crossing audit results, selection + truncation flag, badge counts, and any unmapped layers.
