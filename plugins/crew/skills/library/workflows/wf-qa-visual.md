---
id: wf-qa-visual
title: Visual quality check
type: template
status: ready
description: "Review: how to capture and judge rendered visual output when selected by the composed workflow."
tags: [wf-template, qa, visual-qa]
---

- **Capture**: judge real rendered images at task-specified viewports (never source code); confirm not blank/error (broken capture tools are tool failures, not work defects).
- **Judge**: inspect images directly (stop and say so if unable); assess all views together so regressions show, checking layout, hierarchy, contrast, and legibility where criteria are silent.
- **Evidence**: cite the image region where each criterion holds or fails.

## When to include

Whenever the composed workflow selects visual inspection of rendered output.
