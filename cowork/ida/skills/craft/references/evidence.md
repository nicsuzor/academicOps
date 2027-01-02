# Evidence Base

Empirical findings and adjudications governing the craft standard. Cite relevant rows when a rule is contested.

## Measured Findings

| Finding | Measurement | Source |
| - | - | - |
| Curated skills raise task pass rates | 33.9% -> 50.5% (+16.6pp) across 87 tasks | SkillsBench, arXiv:2602.12670 |
| Small skills outperform sprawling ones | 1-3 focused modules (+19.0pp) vs 4+ modules (+10.1pp) | SkillsBench, arXiv:2602.12670 |
| Self-generated skills degrade performance | up to -11.5pp vs no skill | SkillsBench, arXiv:2602.12670 |
| Positive imperatives outperform negative rules | Significantly higher compliance on affirmative instructions | IFEval, arXiv:2507.22462 |
| Attention across long context is U-shaped | Reliable recall at start and end; misses in middle | Lost in the Middle, arXiv:2307.03172 |
| Instruction hierarchy privileges system/developer | Injection resistance requires privileged placement | Instruction Hierarchy, arXiv:2404.13208 |
| Reason clauses improve generalization | Functional "why" maps rules to pre-trained concepts | arXiv:2310.00492 |
| System prompt rule trimming preserves accuracy | Slashed >80% legacy rules with zero eval degradation | Anthropic Engineering (2025–2026) |
| Static prompt prefix optimizes caching | Up to 90% read-token cost and latency reduction | Anthropic / OpenAI Prompt Caching |
| Boundary-checked tool descriptions reduce failure | Mini-manual descriptions minimize bad tool calls | MCP Discovery Specifications |
| Passive references suffer from low retrieval | Unprompted file references drop to <20% read rate vs >95% under explicit procedural triggers | SkillsBench, arXiv:2602.12670 |
| Negative instruction dilution | Long negative enumerations degrade affirmative task recall by up to 25% | IFEval, arXiv:2507.22462 |
| System-prompt placement beats mid-stream reminders | Moving an incoming-brief invariant from a large mid-stream reminder to the system prompt lifted compliance on a mid-tier client from 0/18 to 6/12 (end-of-body append) and 3/3 (top-of-body prepend); 3/3 probe without auto mode vs 2/3 with auto mode (secondary client already 3/3 pre-injection) | Framework live trials (ADR 0011) |
| Capability removal beats prose bans | Disallowed search tools left in grants caused 5/6 bypasses; removing search grants yielded 24/24 direct-search exclusions with listing/resolve pivots until narrowed, then 0/21 bypasses across fast-tier, mid-tier, and secondary-client runs | Framework live trials (ADR 0012) |
| Bundled `WRONG` / `RIGHT` contrast pairs beat bare imperatives | Bundled self-contained rule + generic contrast pair + opposing-phrase cleanup lifted authoring from 0/3 (2/3 bare rule) to 3/3 and cold-reader judging from 0/2 to 2/2 (small sample) | Framework live trials (proposed PR #3982) |
| Fresh per-round rubric reload prevents multi-turn drift | Requiring fresh skill loading per turn lifted Turn-2 reloads from 0/2 to 2/2 on one client (secondary client remained 0/1 in that round) | Framework live trials |
| Non-converging stop clauses prevent timeout loops | Adding an explicit stop-and-report clause addressed multi-round cycling that caused 367s timeouts (ADR 0017) and yielded 0 loops across a 14-run follow-up smoke suite | Framework live trials (ADR 0017) |
| Literal handoff contracts stop silent condensing | Specifying character-for-character verbatim handoffs lifted exact receipt checks from 0/4 (4/4 condensed) to 5/5 on the affected client | Framework live trials |
| Removing opposing defaults eliminates cross-channel leaks | Deleting conflicting fold/layout phrasing across loaded files dropped CLI markup leaks from 4/5 to 0/40 on one client and 0/35 on the other | Framework live trials |

## Format Limits

- `name`: Kebab-case, <=64 characters, matching directory name.
- `description`: 1-3 sentences (150-400 characters, <=1024 chars); front-loaded affirmative intent (one sentence for subagents).
- Compiled always-on rule / output style (`dist/`): Target <=300-500 words, review trigger 750 words.
- Agent persona / system prompt: Target <=500-800 words, review trigger 1,000-1,500 words.
- Frontmatter: Plain YAML without XML tags.
- Skill body (`SKILL.md`): Target 30-80 lines / 300-800 words, review trigger 150 lines / 1,200 words.
- Workflow template: Target 30-60 lines / 250-500 words, review trigger 100 lines / 800 words.
- Tool description: 150-400 characters, review trigger 800 characters.
- Bundled references (Level 3): Stored one directory deep (`references/`, `scripts/`); target 50-150 lines / 400-1,000 words, review trigger 300 lines / 2,000 words.

## Adjudications

1. **Reasoning vs bare imperatives**: Explain reasoning. Functional clauses help models generalize to unseen cases.
2. **Position and headers over capitalized emphasis**: Signal priority with position and headers, because typography normalizes away and creates attention noise.
3. **Assertive, affirmative descriptions**: Mandatory. Routers under-trigger by default, so descriptions must explicitly claim matching tasks with positive capability and trigger intent. Keep descriptions focused on positive capability and trigger intent rather than speculative negative lists (IFEval, arXiv:2507.22462).
4. **Subagent descriptions**: One concise sentence. Long descriptions dilute orchestrator routing heuristics.
5. **Trigger fields**: Description-only. Auxiliary fields (`when_to_use`) are non-portable across harnesses.
6. **Persona vs. skill decoupling**: Personas define persistent identity and authority; skills define reusable execution recipes kept separate from persona identity and skill internals.
7. **Progressive disclosure**: Frontmatter router (Level 1) -> JIT skill body (Level 2) -> dynamic reference assets (Level 3).
8. **Categorical generality**: Formulate rules covering the entire category rather than ad-hoc quotas or single-session fixes.
9. **Entity abstraction**: Use "the user" instead of personal names.
10. **Self-contained distributed links**: Use standard relative markdown links in distributed framework files, excluding private knowledge-base note/task IDs and wikilinks.
11. **Current state only**: Write operational instructions as current state, leaving out incident and PR references.
12. **Level 3 reference incorporation**: Load Level 3 references via imperative procedural triggers (`If <condition>, read <exact-path>`) rather than passive suggestions ("see references/..."). Inline the structural shape in Level 2 and reserve Level 3 for non-median deep dives (SkillsBench, arXiv:2602.12670).
13. **Empirical evidence isolation**: Operational skill bodies define current rules and contracts without inlining citations. Evidence bases (Level 3) are consulted solely when rules or budgets are contested in review, keeping median execution lean.
