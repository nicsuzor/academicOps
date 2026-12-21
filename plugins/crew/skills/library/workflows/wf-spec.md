---
id: wf-spec
title: Technical specification
type: template
alias: [aops-wf-spec]
description: "Worker: write or update a specification for a non-trivial feature or change -- problem, users, scope, design, interfaces and acceptance -- to the repository's own spec rules."
tags: [wf-template, spec]
---

1. Read the repository's own rules for specs and its document taxonomy, and follow them for placement, naming and form; they win wherever this template differs.
2. State the problem and the people it serves (never agent stories), with in-scope and out-of-scope bounds as current state.
3. Design components, data flow, dependencies and error handling, preferring native platform mechanisms over custom wrappers.
4. Define interfaces precisely enough to build against, and acceptance criteria a reviewer can check.

## Output contract

The specification, placed where the task names.

## When to include

A non-trivial feature, architectural change, or integration where building without a written design invites drift.
