---
name: "argument-map"
description: "Build a reviewable map of a text's argument (thesis chapter, paper, submission, judgment, policy, or an author's own mind map). Gives a charitable reconstruction with every gap tagged, a list of what the argument still needs, and a readable overview page. Use for \"map the argument\", \"what does this argument still need\", \"show me how the chapter hangs together\", or for weaving an author's new notes or diagrams into an existing map. Not for plain extraction, formal sufficiency audits, or non-inferential maps."
---

# Argument Map

Produce three deliverables:

- **Canonical Argdown source**: The single record from which every diagram and page is derived.
- **"What the argument still needs"**: Open issues listed part by part.
- **A readable overview page**: Leads with the synthesis overview and places detailed maps below.

## Before Starting

- **Name four things**: The text, its author, the map's reader, and the map's job (supervising a draft, reviewing a submission, testing a case). If the job is unclear, ask first so there is a standard to judge against.
- **Extend, don't duplicate**: Search for an existing map of the text and extend it rather than starting a duplicate.

## Reconstruct & Integrate

- **Grammar & extraction**: Write top-down plain Argdown using the plain-Argdown notation skill (conclusion first, `<+ <Rule name>: sentence.` or direct `<+ [Premise]: sentence.`, named claims in prose sentences, inline `<_` / `<-` for author-stated caveats, and shared sub-conclusions expanded once in `# Detail`). Validate it with `argdown json --logParserErrors --throwExceptions` and walk `relations[]` to confirm reachability.
- **Match the text's structure**: Lead with the thesis, followed by one Argdown section per part in the text's order.
- **Reconstruct charitably at supportable strength**: Supply unstated premises and warrants needed for validity as assumed items. When wording overstates the evidence (e.g. "veto" where evidence shows "sometimes limits"), narrow the label, quote the original wording in the sentence, and record the narrowed reading as a decision.
- **Tag open items & preserve author calls**: Define the tag legend in frontmatter (`#conflict` covers out-of-thesis branches too; preserve author categories as tags). Tag conflicts, scope choices, and cut-offs and state the question raised rather than deciding them for the author. The renderer colours boxes by these tags.
- **Integrate new material in place**: Insert new items into the part where they do work (never append as a separate section), merge restatements while keeping both locators, and re-check all touching relations.

## Rebuild from Source

Rebuild Excalidraw canvases, SVGs, and the overview page from the canonical Argdown source or knowledge-base note:

```bash
python3 <skill-dir>/scripts/render.py <source-path-or-note-id> [--out <dir>]
```

Run from or pointing `<skill-dir>` at this skill's directory. The rebuild runs through four stages:

1. **Syntax Parsing**: Compiles Argdown source in a temporary directory (reading optional `===` frontmatter for standalone canvases, with no `argdown.config.json`) to a JSON AST via the Argdown parser.
2. **Hierarchical Assembly & Layout**: Maps AST nodes visually ("nest first, arrow last": thesis headline, part zone panels, section columns, rectangular claim cards, dashed open-gap cards, dotted warrant blocks derived from `relations[]` when `pcs` is empty).
3. **Automated Audit**: Runs `pkb-excalidraw` (invoked by `scripts/render.py` for schema validation): `pkb-excalidraw check` (referential integrity, reciprocal `boundElements`, monotonic base-62 fractional indices without trailing zeros), `pkb-excalidraw overlap`, and `pkb-excalidraw arrows-check`.
4. **Rendering & Page Synthesis**: Renders vector SVGs via `pkb-excalidraw screenshot` (invoked by `scripts/render.py` for headless rendering) and generates `<stem>-overview.md` with rendered SVGs, summary metrics, and open-issue audits.

## Check Before Delivering & Record

- **Sound & complete**: Argdown parses cleanly; every `#missing` item has a reason; every quote has a locator; every source relation is drawn, noted on a box, or listed under skipped attributions; spot-check three links back to the text.
- **Readable & faithful**: Inspect rendered SVGs and the overview page at desktop and mobile widths until visually clear; verify all prose cross-references match page order and confirm the output answers the ask.
- **One home & rebuild-only**: Persist the Argdown source and one-line-per-decision log; file any knowledge-base note beside the artefact. Update derived renders by editing the canonical Argdown source and rebuilding.

## Known Toolchain Caveats

- Use prose sentences rather than `{...}` metadata blocks: the Argdown AST exporter (`@argdown/cli`, wrapped by `scripts/render.py`) turns escaped underscores (`\_`) inside `{...}` data fields into non-breaking spaces (`U+00A0`) during JSON export, whereas `\_` in statement text round-trips as `_`. Quote YAML values containing `: ` inside optional `===` frontmatter.
- `scripts/render.py` halts with a non-zero exit status on every `argdown` and `pkb-excalidraw` failure (`check`, `overlap`, `arrows-check`, `screenshot`); inspect its exit status and output, and after any manual canvas edit outside `render.py`, run `pkb-excalidraw check`, `pkb-excalidraw overlap`, and `pkb-excalidraw arrows-check` directly.
