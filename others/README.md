# How much model does a skill need?

Research cutoff: **1 December 2026**. [Open the interactive walkthrough](index.html). The HTML works directly from disk. External papers, datasets and repositories require a connection.

The closest precedent is **Skilldrop**. It benchmarked the same skills across tiers and wrote the results into per-skill manifests. It also tried the second idea in this repository: a dispatcher that delegates to the selected tier. That second experiment led the maintainers to remove the dispatcher. These are separate decisions, each with its own evidence. [Tier-setting RFC](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/rfcs/0073-tiers-from-two-trials.md) · [Dispatcher decision and benchmark](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/MODEL-ROUTING.md)

## What the sources establish

| Question | Finding | How far the evidence goes |
|---|---|---|
| Can the same skill deliver the same verified outcome for much less? | On six release tasks with the same comprehensive skill, Haiku 5.5 and Sonnet 5.5 each passed all 30 runs. Haiku's cost per pass at the study's prices was 91.67% lower. | Every release run in this condition passed every check. The tasks came from one synthetic repository. Across release **and migration** tasks with their corresponding skills, the scores were 58/60 and 60/60. [Raw runs, pinned revision](https://raw.githubusercontent.com/Veliora-pte-ltd/agent-skills-paired-test/ee9d8d520ee98f5f03b73548e85f811646cf9cdd/results/main.jsonl) · [Reproduction and limits](skill-outcomes.md#veliora) |
| Has anyone used such evidence to choose a tier for a particular skill? | Skilldrop's first trial recorded 100% of graded criteria for both Haiku and Opus on `cover-letter`. The mean cost with the skill was about $0.0062 and $0.1637 respectively. Its tier-setting rule used results from two trials. | Two held-out prompts per model for this skill. A rubric judge evaluated criteria, so the result establishes agreement on a score. [First trial per-skill data](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/benchmarks/tiers.json) · [Tier-setting rules](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/rfcs/0073-tiers-from-two-trials.md) |
| Can a weak executor lose ground after loading the skill? | In Skill Transfer, OfficeQA test accuracy with the original skills moved from 17.1% to 8.6% for GPT-4.1-mini and from 52.9% to 57.1% for GPT-5.4. With a skill adapted for the mini model, it recovered to 18.6%. | A 70-case test split. There is a model-by-skill effect. The study does not supply the extra dollars lost on those failures. [Table 3, p. 8](https://arxiv.org/pdf/2611.18624v1#page=8) |
| Can a cheaper model or a dispatcher make the complete job more expensive? | On ten PRs in Tessl's review study, one model's lower token prices translated into 2.8× the baseline review cost and 5.0× the cost per graded major or critical finding. In Skilldrop's separate dispatcher test, running directly cost 42% less and each blind judge preferred it in 17 of 18 pairs. | Tessl counted findings in a selected PR sample. Skilldrop compared a whole delegation path on nine script-free skills. Neither denominator is a general success rate. [Tessl study](https://tessl.io/blog/cheaper-tokens-bigger-bills-token-price-isnt-agent-cost) · [Skilldrop paired records](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/benchmarks/model-router-2026-11-29.json) |
| Can a router save money on full coding issues? | In TwinRouterBench's live track, trained UncommonRoute resolved 75/100 for $25.66. Unrouted Opus resolved 74/100 for $54.73. The rule-based router resolved 73/100 for $172.56. | End-to-end API costs on a fixed, non-random list from two repositories. Equal or similar totals alone cannot identify which issues both systems solved. [v5, Table 3](https://arxiv.org/html/2605.18859v5#S6.SS2) |

## Source notebooks

The four notebooks contain 50 searchable sections. Across the Markdown files, 144 distinct external links point to papers, source code, result records and documentation. Multiple links can refer to the same study.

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
