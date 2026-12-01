# Choosing a model for a skill or a delegated task

The closest precedent is Skilldrop. It published both a comparison of models running the same skill and a separate test of a dispatcher that handed the skill to another agent. The two experiments reached different conclusions. All figures below come from external authors. Repository links identify the inspected revision. Documentation was checked on December 1, 2026.

<a id="skilldrop-calibration"></a>

## Skilldrop measured the same skills on different models

The October 18 Claude CLI benchmark has 224 held-out evaluations across 97 skills per model. The table shows two examples in which Haiku 5.5 and Opus 5.5 each met every scored criterion. Both skills ship scripts. Each model saw two evaluations per listed skill in this trial. The dollar figures are the mean reported generation cost per run with the skill installed, at token list prices. The authors account for judging separately. The percentage is calculated as one minus Haiku cost divided by Opus cost. [Per-skill rows and trial metadata](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/benchmarks/tiers.json) · [Benchmark implementation and cost aggregation](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/run_bench.py)

| Skill | Checks met, Haiku / Opus | Haiku per run | Opus per run | Lower cost with Haiku |
|---|---|---:|---:|---:|
| `cover-letter` | 100% / 100% | $0.006224 | $0.163721 | 96.2% |
| `resume-tailor` | 100% / 100% | $0.006107 | $0.139881 | 95.6% |

These are equal measured scores on the same small set of requests. The source does not establish byte-identical deliverables or general equivalence. Across all 224 evaluations the with-skill scores were 83.45% for Haiku and 85.48% for Opus. A second trial on the same examples also reports 100% for both models on the two listed skills. For `md-to-docx`, light/standard/heavy scores were 71%/64%/79% in trial one and 79%/64%/93% in trial two. The project promoted that skill from standard to heavy. [First trial](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/benchmarks/tiers.json) · [Two-trial results and tier changes, RFC-0073](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/rfcs/0073-tiers-from-two-trials.md)

**Connection to the pilot.** Skilldrop writes the chosen tier into the individual skill manifest and a routing table. Its November decision moved 31 skills, using agreement across two trials, a five-percentage-point tolerance and a policy floor for heavy skills. The standard-tier scores came from one Sonnet run. In this repository the recommendation instead qualifies on whole accepted coding requests and faces distinct frozen held-out requests. [Decision and comparisons](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/rfcs/0073-tiers-from-two-trials.md)

<a id="skilldrop"></a>

## Skilldrop removed its automatic dispatcher after testing it

On November 29, the maintainer sampled three script-free skills from each of three tiers, took the first held-out request for each skill, and repeated it twice. In 18 paired comparisons, direct Sonnet 5.5 cost $1.67 in total and averaged 37 seconds. A light dispatcher that ran a routing rule and handed the work to a child cost $2.87 and averaged 82 seconds. Sonnet and Opus each preferred the direct result in 17 of 18 pairs. They chose different exceptions. On the light tier alone, routed work cost $0.30 versus $0.50 direct, but each judge preferred the direct result in all six pairs. The judges saw differences in wording, including a routing announcement. These are preferences over answers. Functional acceptance and independent effects of the dispatcher, relay and worker model remain unknown. [Maintainer decision, RFC-0093](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/rfcs/0093-agent-design-skills-and-the-router.md) · [All 18 paired records](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/docs/benchmarks/model-router-2026-11-29.json)

The current implementation retains the skill-to-tier map and a local deterministic classifier. It adjusts the declared tier for properties of the request and resolves the result to a model for the selected provider. The caller chooses how to apply the answer. The former child dispatcher shipped through version 1.21.0. **Connection to the pilot.** A profitable model assignment can still make an expensive handoff. The project's direct recommended-model arm and its same-router present/absent comparison address different questions. [Current routing policy](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/MODEL-ROUTING.md) · [Classifier](https://github.com/sananthanarayan/skilldrop/blob/183ce6290b8048183371e6d28d37e5393b35dfa3/route.py)

<a id="mulmoterminal"></a>

## MulmoTerminal searches for a sufficient model

MulmoTerminal tests the models in a user-supplied order on cases intended to use a given skill. A counted pass requires both a passing verdict and observed skill invocation. The search stops when a tier passes every planned attempt. If the ladder finishes without a sweep, it selects the first model tied for the most passes. If no model passes, or the search is incomplete, it returns no recommendation. Cost per pass includes failed attempts, and grader costs have their own field. The user orders the ladder by expected price and receives guidance on model choice. **Connection to the pilot.** This is an implemented calibration rule. Its search can leave higher rungs unmeasured, and its result does not itself configure a dispatcher. [Pull request and author’s verification](https://github.com/receptron/mulmoterminal/pull/3456) · [Selection and accounting code](https://github.com/receptron/mulmoterminal/blob/e7b9843ba370ffa1affa038efaa4709eb0e0b882/common/skillEvalLadder.ts)

<a id="claude-code"></a>

## Claude Code interprets model fields differently depending on who invokes the skill

The portable Agent Skills specification defines optional string-valued metadata and leaves its interpretation to the consumer. It defines no standard field that selects a worker model. Claude Code documents its own top-level `model` field. Running an inline skill via an explicit `/name` can set the model for that turn. When Claude invokes the inline skill itself, the session keeps its model. Restrictions and operating modes can also affect the override. With `context: fork`, the field applies to the child invocation. The `effort` field can set the turn or fork effort, subject to the documented environment override and supported model levels. **Connection to the pilot.** The same skill file can follow a different route on an explicit calibration prompt and a natural evaluation prompt. A trace of the model that did the work resolves this ambiguity. [Agent Skills specification](https://agentskills.io/specification) · [Claude Code frontmatter and invocation semantics](https://code.claude.com/docs/en/skills#frontmatter-reference)

<a id="opencode-plugin"></a>

## An OpenCode plugin reads model metadata and runs the skill in a child

The `jmrona/opencode-plugins` implementation discovers skills with routing metadata and registers a tool per eligible skill. It reads `metadata.model` and an optional `metadata.fallback_model`, creates a child with the calling session as its parent, and submits the skill body and task to the selected model. The code handles unreachable endpoints and timed-out generation. Its fallback responds to serving failures. Task quality is not the fallback signal. **Connection to the pilot.** This is a working code path from a skill declaration to a child request. A benchmark comparing delivered artifacts and whole-request costs would supply the missing evidence on its economics. [Plugin source](https://github.com/jmrona/opencode-plugins/blob/62089dd972b8fbf02cbc22dbffe0ee7b1080e657/skill-model-router/index.ts) · [Metadata and configuration](https://github.com/jmrona/opencode-plugins/blob/62089dd972b8fbf02cbc22dbffe0ee7b1080e657/skill-model-router/README.md)

<a id="governance"></a>

## Skill Governance proposes a preferred tier and a minimum tier

The `dtsong/skill-governance` specification proposes a structured model block in `SKILL.md`. A skill author can name a preferred model, acceptable alternatives, a minimum tier and whether to allow downgrades under budget pressure. The project publishes sample routing configuration and budget thresholds. **Connection to the pilot.** This is a direct design precedent for distributing an advisory recommendation and an acceptable fallback. The cited specification and configuration do not establish which assignments preserve task quality or how often a host honors the policy. [Model routing specification](https://github.com/dtsong/skill-governance/blob/fed670f122251b83f0c86bc2d6de6390fbbc6ba2/specs/SKILL-MODEL-ROUTING-SPEC.md) · [Pipeline configuration](https://github.com/dtsong/skill-governance/blob/fed670f122251b83f0c86bc2d6de6390fbbc6ba2/pipeline/config/model-routing.yaml)

<a id="codex-router"></a>

## A Codex routing skill measured the cost of deciding

The `robertiuoras` skill distinguishes advice for the active chat, selecting a worker at launch and changing the next turn via a CLI controller. Its author reports two live pilots. In V1 a separate triage turn preceded task execution. The router passed 6/6 checks with a median 53,508.5 total tokens, versus 5/6 and 17,473.5 for the Sol/high baseline. In V2 the router started directly on Terra/low and could escalate on failed verification. Both the router and Sol/high passed 6/6. The medians were 28,360.5 versus 17,318 tokens, or 63.8% more for the router. No router-only V2 request escalated. [Routing skill](https://github.com/robertiuoras/Codex-skill-model-reasoning-router/blob/a8ba2c17e758b22a215a500f4639451f9bd4a86d/SKILL.md) · [V1 live pilot](https://github.com/robertiuoras/Codex-skill-model-reasoning-router/blob/a8ba2c17e758b22a215a500f4639451f9bd4a86d/benchmarks/results/V1_LIVE_PILOT.md) · [V2 live pilot](https://github.com/robertiuoras/Codex-skill-model-reasoning-router/blob/a8ba2c17e758b22a215a500f4639451f9bd4a86d/benchmarks/results/V2_LIVE_PILOT.md)

**Connection to the pilot.** Six short synthetic requests per condition, one repetition and a required-term grader make this a test of overhead on short requests. The published aggregates omit raw transcripts. Tokens of different models and cache classes have different prices. Whole-team dollar savings and equivalence on coding tasks remain unknown. [V2 sanitized data and limitations](https://github.com/robertiuoras/Codex-skill-model-reasoning-router/blob/a8ba2c17e758b22a215a500f4639451f9bd4a86d/benchmarks/results/v2-live-pilot-2026-07-22-sanitized.json)

<a id="haiku-ladders"></a>

## An agent-routing skill uses experiments to decide when to retry or escalate

Oskar Austegard’s `agent-routing` skill publishes separate recommendations for work that can be checked cheaply, open-ended work and retries. Its experiment archive lets a reader compare both a complete tie and cases where the stronger worker recovered additional tasks. The dollar figures in these two studies price workers’ **input, cache writes and cache reads only**. They exclude output and the parent. [Skill and escalation policy](https://github.com/oaustegard/claude-skills/blob/5f5e754cedb3f0c6ba92ff2775e9d28fb5374125/agent-routing/SKILL.md)

| External experiment | Same-model retry | Escalation after the same first attempt | What each arm saw |
|---|---|---|---|
| 14 seeded bug repairs, October 7 | Haiku 5.5 → Haiku 5.5, 14/14 for $0.1227 | Haiku 5.5 → Sonnet 5.5, 14/14 for $0.6193 | Both retries received the patch and hidden failure feedback on the same three first-pass misses. [Study and limitations](https://github.com/oaustegard/experiments/blob/6c8b832cd190737f3e7c3c39dd66a0851525c1a9/temporal-routing-headroom/RESULTS.md#haiku-55-as-rung-1-and-the-same-model-informed-retry-2026-10-07) |
| 295 SWE-bench Verified issues, October 9 | Haiku 5.5 → Haiku 5.5, 286/295 for $8.49 | Haiku 5.5 → Sonnet 5.5, 290/295 for $20.59 | After 256 initial successes, the two informed retries recovered 30/39 and 34/39. Sonnet recovered every issue the Haiku retry did. Exact paired McNemar p = 0.125. [Study and accounting](https://github.com/oaustegard/experiments/blob/6c8b832cd190737f3e7c3c39dd66a0851525c1a9/swe-ladder/RESULTS.md) · [Paired records](https://github.com/oaustegard/experiments/blob/6c8b832cd190737f3e7c3c39dd66a0851525c1a9/swe-ladder/data/analysis.json) |

**Connection to the pilot.** The first tie applies to those 14 task verdicts. The second sample covers only Django and SymPy, with one run per task and arm. Its published totals exclude $0.56 in discarded first-round runs replaced after workspace contamination. The retries had access to hidden test diagnostics. This pilot keeps its hidden grader outside the participant workspace. The study also reported 8/39 for an unaided fresh Haiku run and 17/39 for a fresh Sonnet run on the 39 misses. Knowing *why* an attempt failed changed the measured value of switching. [Experimental method and arm definitions](https://github.com/oaustegard/experiments/blob/6c8b832cd190737f3e7c3c39dd66a0851525c1a9/swe-ladder/RESULTS.md)

<a id="down-skilling"></a>

## Changing the instructions for a cheaper model is another intervention

Austegard’s `down-skilling` skill distils instructions and examples for a cheaper model. On three prompt fixtures, the author compared the shipped prompt, the rules with examples removed and a bare task description on Haiku 5.5. Across two replicates, both versions with rules scored 40/40 on rule-determined items. For items requiring a judgment convention, the full prompt scored 22/24, the rules alone 15/24 and the bare prompt 20/24. The author notes that an Opus model derived the convention labels from examples written by an earlier Opus. **Connection to the pilot.** Rewriting a skill changes the intervention. Freezing the same upstream bytes makes a model comparison easier to interpret. This study measures instructions on one model and does not price cross-model substitution. [Skill](https://github.com/oaustegard/claude-skills/blob/5f5e754cedb3f0c6ba92ff2775e9d28fb5374125/down-skilling/SKILL.md) · [Experiment, items and scoring method](https://github.com/oaustegard/experiments/blob/6c8b832cd190737f3e7c3c39dd66a0851525c1a9/downskill-shots/RESULTS.md)

<a id="task-routers"></a>

## Task routers with different decision points

| Implementation | Decision and evidence | Relevance and limit |
|---|---|---|
| `anmol26rajput/agent-model-router` | A skill classifies work, keeps very small edits local and delegates bounded work. The author reports $2.47 for a Sonnet-led routed session versus $2.70 for an Opus-only session over the same 15 requests in a sample project. Light tasks stayed on the parent. | Both the starting model and the routing policy changed. The 15 routing decisions matched the author's rules. An independent functional comparison is missing. [Implementation](https://github.com/anmol26rajput/agent-model-router/blob/6ab47049b17f122e683a1cdbe94cbbb349c375ac/skill/SKILL.md) · [Reported trial](https://github.com/anmol26rajput/agent-model-router/blob/6ab47049b17f122e683a1cdbe94cbbb349c375ac/README.md#real-numbers) |
| `hussi9/skill-router` | A Claude Code hook classifies the child’s own prompt. It can write `updatedInput.model` for light or standard work when the caller supplied no explicit model. Its dispatch decision is separate from selecting which skill to load. | An implementation of model selection at launch, with the original call’s explicit override preserved. Quality and savings require outcome data. [Hook code](https://github.com/hussi9/skill-router/blob/f82714c0e11eae96303df977dfdfc6cb4776d19c/scripts/task_brief.py) |
| `strikeout/model-router` | A skill gives an orchestrator a rubric and model-pinned worker definitions. A separate deterministic Python classifier considers properties including scope and prior failures. | Compares a model's judgment with a rule-based recommendation. The rules and example routes alone do not measure costs. [Routing skill](https://github.com/strikeout/model-router/blob/7288344e8b0eb0e088b45374c1b76ac0169ac19a/SKILL.md) · [Classifier](https://github.com/strikeout/model-router/blob/7288344e8b0eb0e088b45374c1b76ac0169ac19a/scripts/route.py) |
| `NathalieChouLab/model-router-claude` | Profiles assign both model and effort to agent roles. A checkpoint such as failed verification can change the next worker or effort level. | A role or phase can be the unit of assignment even when the user has made one request. The profiles are policy choices. [Profiles and role descriptions](https://github.com/NathalieChouLab/model-router-claude/blob/928de4a41d672b5c82554c018964260c5b1f0823/README.md) · [Checkpoint policy](https://github.com/NathalieChouLab/model-router-claude/blob/928de4a41d672b5c82554c018964260c5b1f0823/skills/model-router/SKILL.md) |
| Venice AI’s `venice-text-routing` | The provider publishes a router skill that can keep work local, filters candidates by required capabilities, input size and privacy, then ranks eligible models by price. | A cross-model eligibility rule can prevent assignments to workers that lack a required tool or modality. The specification supplies no paired quality results. [Provider’s skill](https://github.com/veniceai/skills/blob/8c2c26b101fb1f366fd5e1b20241cf277c05bb2a/skills/venice-text-routing/SKILL.md) |
| `zscole/model-hierarchy-skill` | An OpenClaw skill maps routine work, work requiring specialized capabilities and difficult reasoning to different tiers, with guidance for spawning workers and requesting an upgrade. | Another implementation of a natural-language delegation policy. Its illustrative savings scenario has no task records or grading protocol in the cited file. [Routing skill](https://github.com/zscole/model-hierarchy-skill/blob/9095f8303847a60de9f564659e561f3f6fd0cdc4/SKILL.md) |

<a id="pilot-upstreams"></a>

## Superpowers picks a model for each worker

GitHub showed over 330,000 stars for Superpowers on 1 December 2026. Its `subagent-driven-development` skill already contains a section on model selection. [Superpowers repository](https://github.com/obra/superpowers)

In the exact Superpowers revision used for the Python pilot, the separate `subagent-driven-development` skill tells a coordinator to select a model explicitly for each worker. Mechanical single-file fixes can use the cheapest tier, prose-specified implementation has a mid-tier floor, and architecture gets the most capable model. Its review loop can escalate a worker after repeated fixes. These are instructions for routing tasks inside a development workflow. The pinned `test-driven-development` skill used in the pilot is a different file. [Upstream routing skill at the pilot revision](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md#model-selection)

At the TypeScript pilot’s upstream revision, the same JavaScript/TypeScript plugin includes a specialist agent, `typescript-pro`, whose frontmatter specifies `model: opus`. The declaration belongs to the agent. Its presence does not establish a minimum model for the separate `typescript-advanced-types` skill. Neither source supplies a matched acceptance-and-cost study for the two pinned pilot skills. [Upstream agent definition](https://github.com/wshobson/agents/blob/c96b5f6552dba32e4492307493ee613581430715/plugins/javascript-typescript/agents/typescript-pro.md) · [Pilot workload manifests](../pilot/workload/README.md)

<a id="anthropic-routing"></a>

## Anthropic’s *Building effective agents* describes routing by difficulty

In the routing section, Anthropic gives a simple example. A classifier sends common questions to Haiku and harder questions to Sonnet. The signal can come from an LLM or a conventional classifier. The article describes an architecture and gives no measured cost or accuracy for that example. Superpowers puts a similar choice in a skill. [Anthropic engineering article, originally published 19 December 2024](https://www.anthropic.com/research/building-effective-agents)

<a id="agent-role-models"></a>

## Similar controls in roles, commands and prompt files

- **A reviewed workflow.** Anthropic’s code-review command assigns eligibility checks and instruction-file discovery to Haiku, summary and instruction compliance to Sonnet, and bug investigation to Opus. This is a published task-to-tier assignment inside one complete request. The command itself contains no controlled comparison of review quality or spend. [First-party command](https://github.com/anthropics/claude-plugins-official/blob/d9e78ca5fbf5333a08959c6a0f0ae8cdda83c938/plugins/code-review/commands/code-review.md)
- **A configured worker.** Claude Code subagent definitions can select a model and preload full skill bodies. Codex custom-agent TOML files can set `model` and `model_reasoning_effort`, and GitHub Copilot's custom agent configuration accepts a model. These controls can bind a task-specific role to a tier. A declared profile is insufficient evidence of an actual invocation or of the best model for a skill. [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [GitHub Copilot agent configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- **A command or prompt template.** OpenCode commands accept a model override and can run in a background child that returns its result to the parent. VS Code prompt files can name the language model used for that prompt. Both are execution surfaces for a task template. Their documentation supplies no measured price or quality advantage. [OpenCode command precedence](https://opencode.ai/docs/commands/#execution) · [VS Code prompt file fields](https://code.visualstudio.com/docs/agent-customization/prompt-files)
