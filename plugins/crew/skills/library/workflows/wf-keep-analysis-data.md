---
id: wf-keep-analysis-data
title: Intermediate Analysis Data Workflow
type: template
description: "Worker: persist intermediate datasets from slow, costly, or hard-to-reproduce analyses so follow-up queries and revised assumptions reuse saved data without re-collection."
tags: [wf-template, analysis]
---

1. Skip if collection is fast and trivial to re-run; proceed when slow, costly, rate-limited, or hard to reproduce.
2. Persist the intermediate dataset in a queryable GitHub or PKB destination named by the task, keeping raw source data immutable.
3. Record storage path, format, and scope in the task result.

## When to include

Long-running, rate-limited, or resource-intensive empirical analyses.
