---
title: Task completion
type: template
id: wf-finish
alias: [wf-finish]
default: true
description: "Worker: how a task ends -- output where the composed workflow and task specify, acceptance ticked with evidence, one release status."
tags: [wf-template, finish, lifecycle, default]
---

## What this step does

Ends a task. Output goes where the composed workflow and task specify and the report is honest; review, sign-off, approval, or delivery steps run only when the composed workflow includes them.

## Procedure

Following the composed task's output, escalation, and child-task rules (routing any follow-on task creation in PKB-connected sessions per `crew:q`):

1. Tick each acceptance item only with its evidence; leave an unmet item unticked with the reason.
2. End with one outcome (recorded via the session's release mechanism, or stated in a worker container's final report for the dispatch service to record):
   - `done`: every in-scope item is met. Never wait for review, CI, merge or anyone to use it.
   - `partial`: in-scope work remains, or the next step needs access or approval the worker lacks; say which in the reason.
   - `failed`: the work cannot meet its criteria; give the cause.

## When to include

Every task (the default).
