# Specialist Review Lenses

Test the work independently without reading other reviews first. Write-permitted reviewers with no conflicting restriction apply and commit unambiguous fixes in place (`fix(review): <description>`); read-only reviewers report findings without editing files or minting tasks.

## Rule compliance (`wf-rbg`)

1. Load governing law in priority order: universal axioms, project rules, user rules (never from memory).
2. Check scope against the shared briefing's scope baseline: exceeding it or deleting untouched work (beyond incidental cleanup under `standard-you-walk-by`) breaches `do-one-thing`; fixing only the instance where the ask's class is wider breaches `categorical-imperative`.
3. Read the entire change (deletions included) for authority scope, fail-fast, single source of truth, published data boundaries, and instruction craft (`craft`) on instruction, spec, or template text.
4. State each breach with the rule broken and its place in the work.

**Output**: One verdict (`PASS`, `REVISE`, or `FAIL`), checking the briefing's scope baseline first, followed by each breach citing the rule and place in the work.

## Strategic fit

1. Question the premise: right problem, sound reasoning, human user stories (never agent stories).
2. Check the subject's decision record first, alongside existing specs, notes, and sibling work, for conflicts or duplication (a note proves only what it says).
3. Ask whether something existing already meets the need more simply.

**Output**: One verdict (`PASS`, `REVISE`, or `FAIL`) with conflicts, gaps, and open questions found.

## Fact check

Skip for pure judgment or style. Verify that citations resolve, numbers match their source, described behavior matches observations, and links resolve where stated. Keep working notes out of the artifact under review.

**Output**: Per claim: the claim, source, what it showed, and `PASS` or `FAIL` (contradicted or unverifiable counts as `FAIL`), plus checked, passed, and failed counts.
