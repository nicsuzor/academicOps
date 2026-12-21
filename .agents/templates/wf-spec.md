---
title: Repository specification
type: template
description: "Worker: write or update a specification in this repository per doc-taxonomy conventions, with outcome-level criteria mapped to verification."
tags: [spec]
---

# Repository specification

Writes or updates one specification in this repository. `specs/meta/doc-taxonomy.md` defines where it lives; this template does not restate it.

## Procedure

1. **Ground**: read the existing governing spec and whole target modules. If the purpose is underdefined, release `partial` with the clarification needed.
2. **Enforcement subjects**: if the spec addresses an enforcement rule or mechanism, apply `.agents/rules/enforcement-changes.md` before proposing one. Default to instructions.
3. **Draft**: state observable behaviours and interfaces, never line-number edit recipes.
4. **Verification**: map each acceptance criterion to the check that proves it (a behavioural test where code executes; an agent run for instruction text).
5. **Commit**: when a spec precedes a build, commit both on the same branch.

## Output contract

The spec committed at its canonical path and pushed to the working branch, with acceptance criteria mapped to verification checks.
