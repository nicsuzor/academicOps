---
title: Design new component
type: template
description: "Worker: add a net-new framework hook, skill, script, or command -- confirm no existing component covers it, build minimally, prove it works, and keep hook removal safe."
tags: [workflow, framework, component-design, hooks]
---

# Design new component

Adds a net-new framework capability (hook, skill, script, or command). Not for changes to existing components.

## Procedure

1. **Necessity**: search existing components for the same function and record why they fall short. If one already does the job, stop and report that instead.
2. **Success criteria**: state what the component must do and what observable outcome proves it works.
3. **Build**: maintain one source of truth, reference existing docs rather than copying them, and keep scope minimal.
4. **Prove**:
   - Executable code: run it end to end, adding an integration test where the suite covers that area.
   - A skill: run a task following it and show the run meets the criteria.
   - Never add a test that asserts a file's prose wording.
5. **Indexes**: reconcile every registry or index the component belongs in.
6. **Commit and push**: commit and push to the working branch.

## Hook safety

Hooks load at session start and cannot reload mid-session. Adding a hook is safe. To remove one: replace the script with a no-op stub (prints `{}`, exits 0) and remove its manifest/settings entry in the same commit; delete the stub only in a later commit after sessions restart.
