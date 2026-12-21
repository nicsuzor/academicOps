---
description: "Worker: write or update a specification for a non-trivial feature or change -- problem, users, scope, design, interfaces and acceptance -- to the repository's own spec rules."
id: wf-spec
alias: [aops-wf-spec]
tags:
  - wf-template
  - spec
title: Technical specification
type: template
---

## What this step does

Writes the specification a build will follow, grounded in the existing code and decisions.

## Steps

1. Read the repository's own rules for specs and its document taxonomy, and follow them for placement, naming and form. A spec obeys those rules wherever this template differs.
2. State the problem and the people it serves, and what is in and out of scope, as current state.
3. Describe the design (components, data flow, dependencies, errors), preferring native platform mechanisms over custom wrappers.
4. Define the interfaces precisely enough to build against, and acceptance criteria a reviewer can check.

## When to include

A non-trivial feature, architectural change or integration where building without a written design invites drift.
