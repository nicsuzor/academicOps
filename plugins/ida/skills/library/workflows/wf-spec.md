---
description: "Worker: write a technical specification for a non-trivial feature or change -- problem, users, scope, design, interfaces and acceptance."
id: wf-spec
tags:
  - wf-template
  - spec
title: Technical specification
type: template
---

## What this step does

Writes the specification a build will follow, grounded in the existing code and decisions.

## Procedure

1. Place the specification per the repository's document taxonomy using kebab-case filenames without personal names or persona prefixes.
2. State the problem and who it serves in human user stories (a researcher, operator, reader), never an agent's; refer to the principal as "the user" with gender-neutral pronouns, and specify actions by process without hardcoding specific agents or reviewer types.
3. Say what is in scope and out of scope, keeping the spec current-state (at most one brief bullet on a rejected choice).
4. Describe the design: components, data flow, dependencies, and error handling. Check existing decision records first (adding one only for a real architectural fork) and enforce these design invariants:
   - Prefer native platform, client, format, and build mechanisms over custom wrappers, DSLs, or custom orchestration.
   - Stay harness-, model-, OS-, and shell-agnostic unless specifying an explicit adapter (name model capability tiers `flagship`, `mid-tier`, or `fast` rather than concrete model variants), and avoid single-incident over-fitting, filler slots, or unheld constraints.
   - Keep runtime workflow composition decoupled from plugin rules: never hardcode review selection, routing, reviewer choice, or chained workflow slugs.
5. Define the interfaces precisely enough to build against and write acceptance criteria a reviewer can check.

## Output contract

The specification, placed where the composed workflow and task specify.

## When to include

A non-trivial feature, architectural change or integration where building without a written design invites drift.
