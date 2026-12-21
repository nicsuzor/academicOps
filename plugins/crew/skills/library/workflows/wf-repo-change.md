---
id: wf-repo-change
title: Repository change
type: template
alias: [wf-code-task-base, wf-tdd, wf-doc-base, wf-quick-fix]
description: "Worker: change files in one repository -- code, docs, instructions or config -- run the checks the repository already has, and commit."
tags: [wf-template, base, task, code, docs, tdd]
---

## What this step does

Makes a change in one repository and commits it on the working branch.

## Steps

1. Read the files you change and the repository's own conventions in full first.
2. Where the repository keeps a test suite and the change is to code that runs: write one test of the behaviour through its public interface, see it fail on the assertion, then make it pass. Never for docs, instructions or config.
3. Make the smallest change that meets the acceptance. Delete what it replaces rather than keeping parallel versions, and update any index or README that lists what you changed. When the change fixes a fault or changes a rule, instruction or tool, fix what should have prevented it, at the widest class it governs and no wider.
4. Run the checks the repository already uses on what you changed.
5. Commit with a short message saying what changed and why (no private task, session or PKB ids). In a disposable container, push the branch.

## Output contract

The commit (pushed from a container), and the check results against each acceptance item.

## When to include

Any task whose output is a change to files in a repository.
