---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Keep Each Decision Record as the Standing Decision

## Context and Problem Statement

The 2026-12-27 review of records `0010` through `0023` (PR `#3984`) cut them from 2,792 to 922 lines by collapsing stacked amendments, and surfaced three places where the repository's own guidance disagreed about how a record is kept:

1. `plugins/tools/skills/madr/SKILL.md` asked for 30-60 lines, while [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) steps 3-7 ask a record to carry the class, goal, principles, fixed options, enforcement review, delivery and leakage check, and what would show it wrong.
2. `plugins/tools/skills/madr/README.md` called records point-in-time deliberations and [`specs/VISION.md`](../VISION.md) said rationale lives in git, while the skill itself and the decision-record workflow (`plugins/crew/skills/library/workflows/wf-decision-record.md`) say to rewrite a changed record in place.
3. `[tool.refcheck]` in `pyproject.toml` left `specs/decisions/*.md` out, so nine links to axiom files removed by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) stayed broken across four records (`0014`, `0017`, `0020`, `0023`) without failing CI.

How is a decision record kept so that it stays short, true, and checkable as its decision changes?

### Goal, Principles, and Classification

- **Goal**: One record per subject states the standing decision and why, at the length its required elements need and no more, with links that resolve.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- states how the change process's own records are kept and extends one existing lint check. Instructions carry the practice; the only mechanism is the existing reference check, widened on the cited pattern of broken links in item 3. Zero hooks, zero axiom edits.
- **Trigger, surface, and scope (`.agents/rules/enforcement-changes.md`)**: triggered when a record is written or amended; surfaces are step 3 of the change guide, the `madr` skill, and `make lint`; scope is this repository's records, with the skill's wording kept generic for other repositories.

## Considered Options

- **Option 1: Change nothing** -- The three texts keep disagreeing, so the next round of amendments stacks again and broken links keep passing CI.
- **Option 2: Clarify existing text only** -- Settles items 1 and 2. Item 3 stays: the nine broken links sat in records that had each passed review, so review alone does not catch them.
- **Option 3: Clarify existing text and widen the existing reference check to record links (chosen)** -- States the practice PR `#3984` followed once in the change guide, brings the four texts that touch it into line, and checks record links.
- **Option 4: Immutable point-in-time records, superseded by a new record** -- The classic form. A subject that changed five times in two days ([ADR 0017](0017-two-ida-receipt-checking-chain.md)) would need six records read in order to learn what holds now, against `Current state only`.
- **Option 5: Drop `## History` and leave every earlier position to git** -- Shortest, but a whole-file rewrite hides from a reader that a position was tried and dropped, which is what they need before reopening it. One dated line per position keeps that at little cost.
- **Option 6: Move the delivery and leakage check out of the record onto the pull request** -- Reaches 30-60 lines, but where a rule lives and whom it reaches is current state a later change must read, and a pull request is not where step 1 looks.
- **Option 7: Check every code-span path in records too** -- On 2026-12-27 this flagged more than a hundred spans that are correct as written: files a decision removed, build output under `dist/`, and shortened names. Each would need rewording or an allowance.

## Decision Outcome

Chosen option: **Option 3**.

- **One standing decision per record** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 3): a change to a decision rewrites its record whole, and each superseded position becomes one dated line under `## History`. The record keeps the reasons for what stands; superseded detail lives in git.
- **Each required element once**: a record states each element steps 3-7 ask for once, as briefly as it can be said. The skill's 30-60 lines is the size of a plain record; the elements this repository adds make its records longer by those elements only.
- **The pull request holds the process**: review verdicts, build status, checklists, and copies of instruction text stay on the pull request (or on the task, for a change committed directly), never in the record.
- **Links resolve**: `specs/decisions/*.md` joins the reference check for markdown link targets (`links_only` in `[tool.refcheck]`, read by `scripts/check_refs.py`). Code spans in records stay unchecked because a record rightly names what its decision removed.
- **Texts brought into line**: `plugins/tools/skills/madr/README.md` and `SKILL.md` (upkeep and added sections are the repository's convention), `specs/VISION.md` principle 11, and `specs/meta/doc-taxonomy.md`.

Records `0001` through `0009` predate this practice and are rewritten when next amended.

### Delivery, Leakage, and Placement

- **Audience**: Agents and maintainers writing or amending a decision record in this repository; users of the `madr` skill in any repository.
- **Delivery**: `specs/FRAMEWORK-CHANGE.md` is reached from `AGENTS.md` through `.agents/CORE.md` (`Read first`) and the `specs/README.md` index, from `CONTRIBUTING.md`, and from the classification line of most records since `0007`, which the decision-record workflow has a writer read (`read`; whether a given session follows the path is `inferred`). The `madr` skill builds into `dist/tools-{claude,agy,openclaw}` (`observed` in `make build` output) and loads when invoked (`inferred`). The reference check runs in `make lint` and the `Lint` pull-request check (`read`: `Makefile`, `.github/workflows/lint.yml`; `observed` failing on a record link to a missing file).
- **Leakage**: The `madr` skill reaches other repositories, so its text names no convention of this one and leaves upkeep to the repository. Nothing else ships.
- **Placement**: Step 3 is where a record is written, so the practice sits there once; the skill stays generic; the check extends the one that already guards every other spec.

### Consequences

- Good, because a reader learns what holds from one record, amendments cannot stack, and a link to a removed file fails CI.
- Bad, because the text of a superseded position is recoverable only from git, a record's length is still a judgment, and a stale code-span path in a record is caught only by review.
- **What would show this decision wrong**: Records regrowing stacked amendments or status banners, readers needing git history to act on a record, or record links breaking unnoticed.

## History

- **2026-12-27**: Recorded after PR `#3984` applied the practice to records `0010` through `0023` and named the three disagreements.
