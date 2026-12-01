# Deployed routers and coding-agent experiments

These sources cover a second decision after choosing a skill. Who does the work, when can another model take over, and what does the complete job cost? The figures below belong to the cited workloads.

<a id="jev-open-swe"></a>

## Open SWE chooses a model for the whole coding thread

TypeSafe's Jev reads a request and answers questions with a fixed set of possible answers. For model routing, an application can describe the work each available model handles, ask Jev to choose a tier, then send the original request to the corresponding model. Jev is hosted and its weights are proprietary. OpenRouter offers this as a service under `typesafe/jev-router`, where the policy selects both the model and its reasoning effort. [TypeSafe's decision interface](https://docs.typesafe.ai/concepts/system-one) · [Model availability](https://openrouter.ai/blog/insights/what-is-jev/) · [OpenRouter's Jev Router](https://openrouter.ai/docs/guides/routing/routers/jev-router)

LangChain's MIT-licensed Open SWE provides a coding example. In the published experiment, the first human message determined the model for the entire thread. A live A/B test across **973 threads** compared a three-tier router with running every thread on GPT-6 Astra. Median cost per thread was **$0.94 routed and $2.61 on Astra**. A PR was merged in 29.2% and 27.3% of threads, respectively (p = 0.49). The cost observations cover September 16–22. The public commit that replaced the LLM classifier with Jev dates to September 27. LangChain reports that the switch made classification almost 50 times faster. The incremental effect of Jev on cost per thread remains unknown. [LangChain's experiment and outcomes](https://www.langchain.com/blog/how-to-build-a-model-router-in-the-harness) · [Open SWE source and license](https://github.com/langchain-ai/open-swe) · [Dated Jev integration and code diff](https://github.com/langchain-ai/open-swe/commit/a28480fe38683ad932d460db450eb8ebf042f748)

<a id="jev-codex"></a>

## Jev in Codex — choosing the root model, a child or the next step

The `suenot/codex-jev-router` project published a four-arm comparison on six synthetic tasks. Each task ran three times per arm. All **18/18 runs in each arm** passed the strict checks. The figures below are the authors' API-price estimates from recorded usage across the workflow. The fixed-child total includes a retry. The optional-delegation arm spawned zero children. The MIT repository keeps the model router for reproduction and now defaults to a local evidence-search tool. [Audited run and per-task results](https://github.com/suenot/codex-jev-router-benchmarks/blob/3af424ba50249646c530d4bd434b7db9b521da9d/benchmarks/mixed-2026-09-26/REPORT.md) · [Implementation status](https://github.com/suenot/codex-jev-router)

| How Codex handled the task | Estimated total for 18 runs |
|---|---:|
| Single Sol xhigh session | $0.337455 |
| Sol xhigh with optional delegation | $0.346462 |
| Parent and a fixed Sol high child | $0.786760 |
| Parent and a Jev-selected child | $0.572820 |

Choosing the child with Jev saved **27.2%** against using the fixed child. The same workflow cost **69.7% more** than the single session. Choosing the **root** before launching Codex gave a different trade-off on 12 Django source-reading tasks run twice each. The Jev-selected roots passed 21/24 for $0.184377. The historical Sol high control passed 22/24 for $0.452677. This second comparison used selected tasks and a previously recorded control. [Four-arm audit and direct-root comparison](https://github.com/suenot/codex-jev-router-benchmarks/blob/3af424ba50249646c530d4bd434b7db9b521da9d/BENCHMARK.md#direct-routing-before-the-root-codex-turn)

Two other MIT projects expose different places to make the decision. **optim-jev** can set a Codex child's model and effort when the parent calls `spawn_agent`. Its Codex hook sees the task name and recent parent prompts, while the delegated instructions arrive encrypted. **JevAgentHarness** can switch models between steps of one running agent. In the authors' 20-task Terminal-Bench 2.0 Codex check, both policies solved 17/20. Step routing cut estimated cost by 6.5% and increased elapsed time by 47%. The authors disabled multi-agent tools for that check. [optim-jev adapter](https://github.com/Oqura-ai/optim-jev/blob/main/docs/codex.md#how-it-works) · [JevAgentHarness results](https://github.com/JevAgentHarness/JevAgentHarness/blob/f2932199e1ef1d9f089b51d39430c87be0f560b5/README.md#results) · [Benchmark setup](https://github.com/JevAgentHarness/JevAgentHarness/tree/f2932199e1ef1d9f089b51d39430c87be0f560b5/bench)

<a id="oh-my-openagent"></a>
## Oh My OpenAgent picks a worker by task category

The coordinator calls `task` with a category and a list of skills. In the OpenCode edition, `quick` assigns a small, single-file edit to GPT-6 Luna Fast at low effort. `ultrabrain` assigns a hard reasoning problem to GPT-6.2 Astra at maximum effort. The worker receives the named skills in its prompt. The project publishes these defaults. Their cost per accepted task is unknown. GitHub displayed about 71,300 stars on 1 December 2026. [Repository](https://github.com/code-yeongyu/oh-my-openagent) · [Delegation guide](https://github.com/code-yeongyu/oh-my-openagent/blob/ef823def6b4420a50280d28f2ef55a4f3cda0d2c/docs/guide/orchestration.md#categories--skills) · [Category definitions](https://github.com/code-yeongyu/oh-my-openagent/blob/ef823def6b4420a50280d28f2ef55a4f3cda0d2c/packages/omo-opencode/src/tools/delegate-task/openai-categories.ts)

<a id="claude-code-router"></a>
## Claude Code Router gives the parent a model menu

An operator describes the available models. The project's example assigns code search, summaries and small edits to a fast, low-cost model. The gateway adds those descriptions to Claude Code's delegation tool. The parent puts its choice in a tag at the start of the worker prompt. The gateway reads the tag, removes it and routes the request. Request logs expose the resolved model. The cited guide gives no comparison of graded outcomes or spend. GitHub displayed about 38,400 stars on 1 December 2026. [Repository](https://github.com/musistudio/claude-code-router) · [Routing guide](https://github.com/musistudio/claude-code-router/blob/6b6ca0cbc47398fb95d55cf01cc5734d45da1130/docs/src/content/docs/en/configuration/routing.md) · [Gateway implementation](https://github.com/musistudio/claude-code-router/blob/6b6ca0cbc47398fb95d55cf01cc5734d45da1130/packages/core/src/gateway/claude-code-router-plugin.ts)

<a id="swe-router-skill"></a>
## A skill that recommends the cheapest model above a quality floor

The `/swe-router` skill reads the change and repository, assigns a complexity bucket and sets a quality floor. It looks up models in a benchmark and recommends one the developer can select. It can also advise staying put. The switch is manual. This is a close precedent for publishing a recommendation grounded in evaluations. The key used for lookup is a class of changes. [Skill and source repository](https://github.com/aarora79/agentic-coding-harness-benchmarks/tree/5749cfa9bbea0e38b8e12fc668e96cd456fd5252) · [Evaluation and joined per-task results](https://github.com/aarora79/agentic-coding-harness-benchmarks/blob/5749cfa9bbea0e38b8e12fc668e96cd456fd5252/docs/swe-router-evaluation.md)

The evaluation joins recommendations to existing runs on the same 21 tasks. The selected runs total $137.16 and average 78.99 on the judge's 100-point scale. Always using Opus 5 totals $251.04 and scores 82.83. Four requests had no model above the floor. Across three classifications with the same prompt, all three agreed on the floor on only 14/21 tasks. This is an in-sample cost–quality tradeoff. An independently held-out run including recommendation overhead would answer a different question. [Evaluation, table and caveats](https://github.com/aarora79/agentic-coding-harness-benchmarks/blob/5749cfa9bbea0e38b8e12fc668e96cd456fd5252/docs/swe-router-evaluation.md)

<a id="delegation-cost"></a>
## Claude Model Router measures the cost of the handoff

Manuele-T compared blocked delegation, spontaneous delegation, a routing skill and an Opus parent with Haiku workers. The study priced tokens from session transcripts at API list rates. On one small feature, Opus alone averaged $0.67 and forced use of a Haiku helper averaged $0.46. On a small bug fix in the same project, the ordering reversed, $0.22 and $0.24 respectively. The skill-routed arm cost $0.40 on that fix. All setups passed the hidden tests and the full suite on both tasks, with two runs per setup. The wording “forced Haiku” in these tables includes the Opus parent. [v1 methods and trace verification](https://github.com/Manuele-T/claude-model-router/blob/6112d9faef537d50143ebc5e9ccf7b32aa320bff/docs/v1-results.md) · [v2 coding tables](https://github.com/Manuele-T/claude-model-router/blob/6112d9faef537d50143ebc5e9ccf7b32aa320bff/docs/v2-results.md)

On five harder coding tasks in v2, the sum of mean costs was $0.26 for Haiku alone and $4.36 for Opus alone. The author reports matching hidden-test scores, differences in qualitative checks, defects in three graders, and restricted access to the private small project. Repricing a worker's traffic as Opus would also miss the extra reading and verification that delegation introduces. [Five-task comparison and limitations](https://github.com/Manuele-T/claude-model-router/blob/6112d9faef537d50143ebc5e9ccf7b32aa320bff/docs/v2-results.md)

<a id="agent-model-router"></a>
## Agent Model Router sizes the request before delegating

Anmol Rajput's skill assigns light, regular and heavy work to three tiers. The parent can handle short work itself, delegate a self-contained request or suggest a manual switch for a discussion. The author's 15-request demonstration reported $2.70 for an all-Opus session and $2.47 for the router with a Sonnet parent. Three heavy requests reached an Opus helper. No light request reached Haiku. Both the parent model and routing policy changed. The reported agreement with routing rules gives no independent functional grade. [Pinned implementation and demonstration](https://github.com/anmol26rajput/agent-model-router/tree/6ab47049b17f122e683a1cdbe94cbbb349c375ac)

<a id="effortmining"></a>
## Effortmining calibrates reasoning effort for each class of subtask

This Claude Code project keeps the model fixed and dispatches to worker definitions with different effort settings. It fits a six-class table. On its Opus 4.8 pilot, the calibrated policy used 64.7% fewer **output tokens** than assigning every subagent `xhigh`, at 100% aggregate pass in both arms. The repository gives three repetitions per cell. The coding refit recorded 16/18 at low and 18/18 at medium. Two preregistered composite tests failed to deliver the hoped-for win. Whole-request dollars and parent costs cannot be read from the output-token percentage. [Implementation and calibration](https://github.com/nagisanzenin/effortmining/tree/09090cf7cbca3f6cbf35fe54f018f675bdb49c65) · [Benchmark history](https://github.com/nagisanzenin/effortmining/blob/09090cf7cbca3f6cbf35fe54f018f675bdb49c65/docs/BENCHMARK-STORY.md)

<a id="aider"></a>
## Aider assigns an architect and an editor

Aider lets one model plan a code change and another express it in the edit format. Its 2024 code-editing benchmark reported 85% with o1-preview as architect and either DeepSeek or o1-mini as editor. The experiment also varied the edit format. This is an implemented role split with task scores. Attributing an end-to-end dollar saving to that score would require a cost comparison. [Author's benchmark and format comparisons](https://aider.chat/2024/09/26/architect.html) · [Model role configuration](https://aider.chat/docs/config/adv-model-settings)

<a id="advisor"></a>
## Anthropic's cheaper executor can consult a stronger advisor

The executor keeps tools and task state, and can call a stronger model for advice. Anthropic reported a 2.7 percentage point increase on SWE-bench Multilingual at 11.9% lower cost per task for Sonnet 4.6 with an Opus 4.6 advisor against Sonnet alone. Five trials covered 300 problems in nine languages. The solo arm used adaptive thinking. The advisor arm used a suggested prompt and turned thinking off. A later internal coding benchmark reported a 1.7-point gain at roughly 2.1 times the executor's cost, at the edge of run-to-run noise, for a different pairing. Prices, model identities, prompts and consultation frequency all qualify these findings. [First-party experiment and footnote 1](https://claude.com/resources/articles/the-advisor-strategy) · [Later benchmarks and consultation rates](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)

<a id="swe-temporal"></a>
## SWE-Router uses the opening turns to decide whether to restart

In the paper's design, a cheaper agent begins work. A learned value head reads a short trajectory and can continue that agent or dispatch a stronger one from the original issue. On the 100 genuinely held-out SWE-bench Verified instances, the authors' three-turn routing curves improve over prompt-only baselines for both tested pairs. The paper evaluates thresholds on collected trajectories. Route-AUC measures the curve across operating points. It does not specify the dollars a fixed production policy will save. [Paper, Figure 2 and Appendix A](https://arxiv.org/html/2607.00053v1)

<a id="timeout-cascade"></a>
## Timeout cascades quantify the cost of a failed first attempt

Zhou and colleagues collected single-model trajectories, then **simulated** two-stage policies on the 466 SWE-bench Verified issues with complete traces for both GLM-4.7-Flash and GLM-4.7. The small model gets the first attempt. A timeout or failed test triggers a cold restart. With a 120-minute first-stage budget, the replay went from 2,585 to 2,160 GPU-hours (−16.4%) and from 71.2% to 73.4% resolved. Mean sequential time per issue rose from 41.6 to 84.5 minutes. The replay has access to benchmark test outcomes for escalation. Live router spend, an API tariff and a gate available to a real user are separate questions. [Methods IV-F–G, Table I and latency analysis](https://arxiv.org/html/2611.24324v1)

<a id="triage"></a>
## Triage proposes a pre-execution decision using code health

Madeyski proposes routing by task metadata and code-health measures, with a common verification gate across three tiers. The paper derives break-even conditions and lays out a 300-issue SWE-bench Lite protocol. The 300 is a planned sample size. The paper reports analytical conditions, leaving realized savings open. [Triage proposal](https://arxiv.org/abs/2604.07494v1)

<a id="mera"></a>
## MERA adapts the small model as well as the skill

MERA learns from failed calls, updates a collection of procedures and fine-tunes the smaller model. Its verifier can escalate to a larger model. On 582 held-out HumanEval and MBPP problems, the authors report a three-seed mean of 88.3% passing with the deployed policy versus 86.9% with the larger model alone. Normalized serving costs are 60.8 and 100 respectively under an assumed 1-to-10 small-to-large invocation price ratio. The intervention includes weight updates and access to executable tests. The cost ratio is a modeling assumption. [Setup and Tables 1–2](https://arxiv.org/html/2608.10333v1)

<a id="service-routers"></a>
## Model selection available in inference services

| Implementation | Decision and observable evidence |
|---|---|
| Amazon Bedrock intelligent prompt routing | Chooses between two models in one family using predicted response quality and a configurable difference threshold. The documentation identifies specialized workloads as a limitation. [AWS routing guide](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-routing.html) |
| GitHub Copilot Auto | Considers task complexity and the chosen routing preference. GitHub documents switching along cache boundaries or large changes in conversation complexity. A billing discount and a routing gain are distinct components of a price comparison. [Copilot Auto selection](https://docs.github.com/en/copilot/concepts/models/auto-model-selection) |
| Microsoft Foundry Model Router | Filters eligible deployments by pool, region and request requirements, ranks them using the request text and applies the selected policy. [Microsoft's routing sequence](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router-how-it-works) |
| OpenRouter Auto | Selects a model and reasoning effort per request. Optional response metadata exposes resolved models, candidates and rationale. [OpenRouter Auto documentation](https://openrouter.ai/docs/guides/routing/routers/auto-router) |
| vLLM Semantic Router | Open-source policy layer selects or combines backends per call while the harness manages tools and task state. [Implementation](https://github.com/vllm-project/semantic-router) |

These are implementation references. Each cited document describes a selection mechanism. None of these entries supplies a paired measurement for this repository's two skills.

<a id="authoring"></a>
## Testing a skill on each intended model

Anthropic's authoring guide explicitly asks authors to exercise a skill across the models that will use it. It raises a concrete issue for a shared skill file: instructions sufficient for Opus can require more detail for Haiku. This is guidance from the platform owner. Matched task outcomes come from the separate experiments in [Skill outcomes](skill-outcomes.md). [Skill authoring guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
