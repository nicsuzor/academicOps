---
id: wf-spec
title: Technical specification
type: template
description: "Worker: write a technical specification for a non-trivial feature or change -- problem, users, scope, design, interfaces and acceptance."
tags: [wf-template, spec]
---

1. Place per the repository's document taxonomy in kebab-case without personal names or persona prefixes.
2. State the problem and human user stories (never agent stories) with current-state in-scope/out-of-scope bounds (at most one brief bullet on a rejected choice).
3. Design components, data flow, dependencies, and error handling after checking existing decision records (adding one only for a real architectural fork), preferring native mechanisms and following `craft`.
4. Define build-ready interfaces and verifiable acceptance criteria.

## Output contract

The specification placed where the composed workflow and task specify.

## When to include

A non-trivial feature, architectural change, or integration where building without a written design invites drift.
