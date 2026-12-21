---
id: wf-tdd
title: Red-green tests
type: template
description: "Worker: red-green test cycle for a code change, only in repositories that already keep a test suite."
tags: [wf-template, tdd]
---

Include only for executable code in a repository that already keeps a test suite (never docs, instructions, config, or repos without tests).

1. Write one hermetic test of public behavior with independently derived expected values (no wording, private helper, call-order, or mock-log assertions; no network, live services, clock, or unseeded randomness).
2. Run it and confirm it fails on the assertion.
3. Make the smallest fix turning it green, then run the repository's suite. Never commit a failing test.

## Output contract

The test, red-then-green output, and suite result in the report.

## When to include

A code change in a repo with a test suite where the task's class or ask warrants a regression test.
