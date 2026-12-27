# Plan View

Draws the planned process of a decomposed objective as a formal structure, so a reader can judge how the plan is assembled (for instance, its balance of research, build and review) without reading any task's substance. It shows which steps exist, which workflow templates each is composed from, which stage of the backbone composite each fills, and what waits on what. It never shows task status, assignee or progress: those live on the tasks.

## Input

- The id of the decomposed objective's top-level task.
- For each task beneath it: id, title, prerequisite edges, and the templates and stage recorded in its sources appendix.
- The backbone composite's ordered stages, from the workflow library.

## Steps

1. Walk the top-level task's descendants. For each, take its id, a short slug label (two to four words from the title), its prerequisite edges, the templates it is composed from, and the stage it fills.
2. **Stage strip.** List the backbone composite's stages in order; mark each stage a step fills and name those steps beneath it.
3. **Graph.** A left-to-right flowchart in inline text-based diagram syntax supported by the tracker (such as Mermaid, which renders directly in Markdown without external image files). One box per step: the slug on the first line, the id of each task carrying the step on the line below. One edge per prerequisite relationship, from the prerequisite to the dependent.
4. **Colour by workflow.** One colour per workflow template. A step takes the colour of the most specific template it is composed from: the one filling its stage, not the base every task shares. A step recording no template takes a neutral dashed outline. Add a legend mapping each colour to its template slug.
5. **Table.** One row per step: slug and id, stage, templates composed from, and the steps it waits on, by slug.
6. Write the strip, graph, legend and table as one `## Plan` section on the top-level task, replacing any earlier one in full. A later run redraws from the graph as it then stands, carrying added detail and changed steps.

## Output contract

- A `## Plan` section on the top-level task holding the stage strip, the graph with its legend, and the table, drawn from the current graph.
- Every task beneath the top-level task appears in exactly one box, and every prerequisite edge among them appears once.

## When to include

Every decomposition of an objective into a task tree, and every run that changes that tree.

## Optional Record Layer

What each step actually did, and where the tree departs from its templates' contracts, is a separate layer left out of the plan view itself. Add it when reviewing a decomposed plan that has started executing, so the reader can see how the plan played out, not only how it is assembled.

### Input

- A plan view of the tree: its steps, their templates and stages.
- Each step's task record, and the full text of every template the plan view names.

### Steps

1. For each step whose record is terminal, state in one line what it produced, with a pointer to the artefact.
2. Check each template's stage and output contracts against the tree. List each departure in one line naming the contract term and the steps concerned: a stage no step fills, a stage filled by work of another kind, an isolated-session review collapsed into the builder's session, a step recording no template.
3. Attach the full text of each template used, collapsible where the medium allows.

### Output contract

- A note holding the per-step lines, the departures, and the template texts, linked from the top-level task's `## Plan` section.
- Every departure names the template contract term it departs from.
