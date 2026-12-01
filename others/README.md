# Which model should run a skill?

[Open the interactive guide](index.html) · Research through 1 December 2026

**Start with Tessl’s 880 evaluations.** Across 11 Node.js skills, Sonnet 4.6 averaged 93.3% on Tessl’s rubric for $0.31 per run. Opus 4.7 averaged 94.5% for $1.00. Haiku 4.5 scored 61.2% without a skill and 84.3% with one. The article reports rubric scores. The public table has eight model rows and gives costs for the four Claude models. [Tessl’s April study](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47) · [Results for all eight models and the grading method](skill-outcomes.md#tessl)

## Where to look next

- **A skill that chooses a worker.** Superpowers had over 330,000 GitHub stars on 1 December 2026. Its development skill assigns cheap models to small edits and the strongest model to architecture. Oh My OpenAgent implements a similar choice in code. The coordinator names a task category and the skills to give the worker. [Superpowers’ model selection rules](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md#model-selection) · [Oh My OpenAgent](field-implementations.md#oh-my-openagent) · [Anthropic’s *Building effective agents*](https://www.anthropic.com/research/building-effective-agents)
- **A recommendation stored with the skill.** Skilldrop used two rounds of evaluations to update its tier list. It also tried delegating each request through a separate agent. In 18 pairs, direct runs totaled $1.67 and delegated runs totaled $2.87. Skilldrop removed the dispatcher and kept the list. [Tier decisions](skill-and-agent-routing.md#skilldrop-calibration) · [Dispatcher test](skill-and-agent-routing.md#skilldrop)
- **Can Jev choose the model for a coding request?** LangChain uses Jev in Open SWE. In a separate Codex experiment, all 18 runs per policy passed. Having Jev choose a child saved 27.2% against a fixed child, while using one model for the whole request was cheaper still. [Open SWE](field-implementations.md#jev-open-swe) · [Codex costs by execution path](field-implementations.md#jev-codex) · [Tests of what Jev adds to a router](routing-research.md#jev-routing)
- **The same checks at a lower cost.** With Veliora’s release skill, Haiku and Sonnet both passed 30/30 runs. Haiku cost 91.67% less per pass at the study’s prices. Adding migration tasks brought Haiku to 58/60 and Sonnet to 60/60. [Pinned records and reproduction](skill-outcomes.md#veliora)
- **Where the cheaper choice failed.** On 70 OfficeQA cases, GPT-4.1-mini scored 17.1% without skills and 8.6% with the original skills. In a separate Tessl code-review study, one lower-priced model cost 2.8 times as much per review as the baseline. [OfficeQA results](skill-outcomes.md#skill-transfer) · [Cost of a completed review](skill-outcomes.md#tessl-review)
- **Routing through a full coding issue.** On 100 issues, TwinRouterBench’s trained router solved 75 for $25.66. Unrouted Opus solved 74 for $54.73. The rule-based router solved 73 for $172.56. [Live benchmark and API spend](routing-research.md#twinrouterbench)

## Source notebooks

The HTML guide works offline. Its source index searches all four notebooks. External sources open online.

- [Skills, manifests and agent implementations](skill-and-agent-routing.md) covers author-declared model tiers, eval-backed recommendations, client behavior, and skills that route or delegate.
- [Model × skill outcomes](skill-outcomes.md) covers paired checks, judged adherence, evidence of model-specific regressions and cost per useful result.
- [Field implementations and coding-agent experiments](field-implementations.md) covers calibrated task classes, handoff overhead, architect/editor roles, consultation, escalation, and deployed inference services.
- [Model-routing research](routing-research.md) covers learned and rule-based routers, cascades, comparative benchmarks and end-to-end software-agent measurements.

## How the evidence was found and read

We started with the precedents named in the [pilot protocol](../PROTOCOL.md). Three parallel searches covered skill and subagent implementations, paired skill evaluations, and the model-routing literature. A further pass looked for coding-agent deployment costs and counterexamples. We searched GitHub, arXiv, academic publication sites, vendor documentation and authors' engineering blogs, then followed citations to original papers, implementation files, result tables and raw runs where available.

Search terms included `SKILL.md model tier recommended model`, `skill model routing calibration`, `skill transfer weak model`, `agent skills paired test`, `routing SWE-bench cost`, `subagent reasoning effort calibration`, and `LLM routing cost quality cascade`. Inclusion required a public primary source describing the mechanism or its evaluation. Work on selecting among skills appears only when it clarifies a failure mode for choosing an executor. Papers, code and datasets from one study are treated as related evidence. This is a broad, dated search of publicly discoverable material. Private experiments, unindexed repositories and later revisions leave open the possibility of additional precedents.

For quantitative claims we identify the baseline, workload, outcome and cost unit. Four distinctions matter when comparing the records:

- **Identical acceptance** means both executions met the declared checks on the same request. The accepted artifacts can differ. A tied mean score gives less information about individual requests.
- **Billed spend, priced usage, output tokens and GPU-hours** answer different questions. Many reports reconstruct cost from traces. The guide preserves the authors' units and identifies retrospective policy replays.
- **An available recommendation, a requested model and the model that did the work** are three observations. A manifest or product manual can establish the first while leaving the other two unknown.
- **Expensive failures belong in the numerator.** This pilot divides the price of all attempts by their number of passes. A reviewer priced per finding, or a judge scored per criterion, has a different denominator. [Accounting and evidence rules](../PROTOCOL.md)

## The open comparison for this repository

The public findings support testing a revision-specific recommendation for a skill. They do not determine the winner for either coding profile here. The pilot freezes a qualifying model on separate calibration requests, then compares a populated and an empty mapping with the same router installed. Direct execution at every start supplies the baseline. Its hidden checks, routing traces, TDD observations, and parent-plus-child costs each answer a distinct question. The material in this directory is external research. [Experiment protocol](../PROTOCOL.md) · [Coding workloads](../pilot/workload/README.md)
