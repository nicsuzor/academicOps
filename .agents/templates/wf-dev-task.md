---
title: Framework development task
type: template
description: "Worker: framework development task -- read full target files, keep governing specs accurate, change code with behavioural tests where covered, and commit to the working branch."
tags: [development, spec, testing]
---

# Framework development task

Covers a development task in this repository that modifies executable code.

## Procedure

1. **Read full context**: read the governing spec and whole target files (and their callers), never line slices.
2. **Spec**: where behaviour changes, update the governing spec in the same commit so it states the new behaviour.
3. **Build**: make the code change. Where executable behaviour changes and the suite covers that area, add or adjust a test that would catch the defect. Tests verify behaviour and outputs, never prose wording; pure instruction and spec changes owe no test.

## Output contract

Spec and code committed together and pushed to the working branch, with check output cited in the report.

## When to include

Development tasks in this repository that change code that executes.
