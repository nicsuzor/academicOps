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
2. State the problem and who it serves in human user stories (a researcher, operator, reader) and define in-scope vs. out-of-scope bounds in current state (at most one brief bullet on a rejected choice).
3. Describe the design (components, data flow, dependencies, error handling), check existing decision records first (adding one only for a real architectural fork), prefer native platform/client/build mechanisms over custom wrappers or orchestration, and follow the instruction craft standard (`craft`).
4. Define the interfaces precisely enough to build against and write acceptance criteria a reviewer can check.

## Output contract

The specification, placed where the composed workflow and task specify.

## When to include

A non-trivial feature, architectural change or integration where building without a written design invites drift.
