# What happens when different models use the same skill?

Evidence reviewed on 1 December 2026. A release-task experiment contains an example of two model tiers passing every check at markedly different costs. Other studies show the same skill can help one model and hurt another. The comparisons below identify the verifier, the unit of cost and the set of requests behind each claim.

<a id="veliora"></a>

## Veliora · all checks passed on six release tasks for about one twelfth of the cost

Veliora tested a Claude Code agent on release and database migration tasks in one synthetic Python repository. Each run started from a clean copy. A script checked the resulting repository against 10–14 requirements, including release files, changelog ordering and git state. The published data contain five repeats per task for Haiku 5.5 and Sonnet 5.5. Both received the same human-written comprehensive skill for releases. [Study and limitations](https://veliora.works/engineering/do-agent-skills-pay-for-themselves/) · [Pinned repository and verifier](https://github.com/Veliora-pte-ltd/agent-skills-paired-test/tree/ee9d8d520ee98f5f03b73548e85f811646cf9cdd)

| Six release tasks, five repeats each | Runs passing all checks | Estimated total USD | Estimated USD per pass | Median wall time |
|---|---:|---:|---:|---:|
| Claude Haiku 5.5 | 30/30 | $0.11393 | $0.003798 | 12.50 s |
| Claude Sonnet 5.5 | 30/30 | $1.36708 | $0.045569 | 10.40 s |

**Recalculation from the authors’ run records.** Haiku cost **91.67% less per verified release**. Every repeat of every task passed on both models. The evidence establishes equality under the release checker. On the full workload, including migrations, the same comprehensive-skill condition produced **58/60** passes on Haiku and **60/60** on Sonnet. Veliora deliberately designed the release tasks around house rules absent from the starter. This six-task subgroup illustrates where tiering can work. Its size, single repository and repeated tasks limit any estimate of future reliability. Runs used API token counts, including cache reads and writes, at the authors’ dated prices. Wall times came from a shared machine running up to six jobs concurrently. [Run records](https://raw.githubusercontent.com/Veliora-pte-ltd/agent-skills-paired-test/ee9d8d520ee98f5f03b73548e85f811646cf9cdd/results/main.jsonl) · [Published whole-suite and per-task counts](https://github.com/Veliora-pte-ltd/agent-skills-paired-test/blob/ee9d8d520ee98f5f03b73548e85f811646cf9cdd/results/summary.md)

<details>
<summary>Reproduce the release-only table from the pinned JSONL</summary>

Save the linked run records as `main.jsonl` and run the following Python in that directory. The SHA-256 binds the calculation to the exact 527-row file. Costs sum all attempts in each arm.

```python
from collections import Counter
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from statistics import median

data = Path("main.jsonl").read_bytes()
assert hashlib.sha256(data).hexdigest() == "c865959e138f645d6ec98bac4ab9d9bfcd3fc91964506dee4735c9b1aa666c55"
records = [json.loads(line, parse_float=Decimal) for line in data.splitlines()]
assert len(records) == 527
cost_per_pass = {}
for model in ("claude-haiku-5-5", "claude-sonnet-5-5"):
    runs = [r for r in records if r["phase"] == "main" and r["model"] == model
            and r["family"] == "release" and r["condition"] == "comprehensive"]
    tasks = Counter(r["task"] for r in runs)
    assert len(tasks) == 6 and set(tasks.values()) == {5}
    assert len({(r["task"], r["rep"]) for r in runs}) == 30
    passes = sum(r["passed"] for r in runs)
    total = sum(r["cost_usd"] for r in runs)
    cost_per_pass[model] = total / passes
    print(model, passes, len(runs), total, total / passes, median(r["wall_s"] for r in runs))
saving = 1 - cost_per_pass["claude-haiku-5-5"] / cost_per_pass["claude-sonnet-5-5"]
print(f"Haiku reduction per pass: {saving:.2%}")
```

</details>

<a id="skillsbench"></a>

## SkillsBench · models differ even with the same curated skill catalog

The June v4 paper compares 18 model–harness configurations on 87 tasks, with and without curated skills. Across its selected trials, average task-macro resolution rose from **33.9% to 50.5%**. With skills, OpenHands with GPT-5.5 reached **67.3% at $1.67 per trial**. The same harness with Claude Opus 4.8 reached **54.1% at $14.02**. These dollar values are mean LiteLLM-computed costs on priced trials. Missing prices in Appendix L remain unknown. The authors selected up to three trials per cell, preferring healthy trials over timeouts, and filtered out low-signal tasks during benchmark construction. The aggregate measures performance on this selected task set. [Version 4, experiment and Appendix L](https://arxiv.org/html/2602.12670v4) · [Harness and tasks](https://github.com/benchflow-ai/skillsbench) · [Live leaderboard with submission and timeout notes](https://www.skillsbench.ai/)

The February v1 release separately reported **27.7%** for Haiku 4.5 with skills, **22.0%** for Opus 4.5 without them and **45.3%** for Opus with them, all in Claude Code on the original 84-task evaluation. Changing which comparison receives skills changes the conclusion. Its Gemini cost comparison used hypothetical standard, uncached prices. Keep those estimates and the original task set separate from v4. [Version 1, Tables 3 and 13](https://arxiv.org/html/2602.12670v1)

<a id="tessl"></a>

## Tessl ran 880 evaluations on 11 Node.js skills

**Sonnet 4.6 scored 93.3% for $0.31 per run. Opus 4.7 scored 94.5% for $1.00.** Both had access to the same skills. Sonnet averaged 125.1 seconds per run, Opus 158.9. Baptiste Fernandez and Simon Maple published the results on 21 April 2026. [Anthropic, OpenAI, or Cursor model for your agent skills? 7 learnings from running 880 evals (including Opus 4.7)](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47)

Tessl generated up to five tasks from each of Matteo Collina’s 11 Node.js skills. The agent tackled each task twice per model, once with access to the skill and once without. The score measures how well the result followed criteria drawn from the skill. The authors did not publish counts of tasks that passed every criterion. [Evaluation method](https://tessl.io/blog/a-proposed-framework-for-evaluating-skills-research-eng-blog) · [Source skill collection](https://github.com/mcollina/skills)

| Model | Score without skill | Score with skill | Mean cost per run with skill |
|---|---:|---:|---:|
| Claude Opus 4.7 | 80.5% | 94.5% | $1.00 |
| Claude Opus 4.6 | 77.1% | 93.8% | $0.53 |
| Claude Sonnet 4.6 | 75.6% | 93.3% | $0.31 |
| Claude Haiku 4.5 | 61.2% | 84.3% | $0.12 |
| GPT-5.4 | 75.9% | 92.7% | Unreported |
| GPT-5.3-Codex | 75.8% | 91.9% | Unreported |
| GPT-5-Codex | 73.8% | 85.1% | Unreported |
| Cursor Composer 2 | 73.6% | 90.5% | Unreported |

Haiku gained the most from adding a skill, up 23.1 percentage points. Opus 4.7’s own cost rose from $0.61 to $1.00 when given the skill. The platform reported no costs for OpenAI or Cursor. The article’s introduction mentions nine models. Its results table names the eight shown here. [Tessl’s results and cost breakdown](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47)

The earlier three-skill study gives finer-grained results. On the commit-message scenario of `nodejs-core`, adding the skill changed Haiku from 90% to 86%, Opus from 97% to 90%, and left Sonnet at 100%. On `fastify-best-practices`, all three improved, with Haiku rising from 34% to 89%. The associated `review-model-performance` workflow generates scenarios and evaluates variants. Its output can guide a recommendation before runtime. [March experiment and workflow](https://tessl.io/blog/your-skill-works-on-opus-does-it-make-haiku-worse-benchmarking-ai-skills-across-claude-models) · [Variant comparison documentation](https://docs.tessl.io/improving-your-skills/comparing-with-test-variants)

<a id="tessl-followups"></a>

## Tessl follow-ups · target scores, cheap screening and model revisions

- **A near match on a cheaper host.** Across a harness run featuring 19 configurations, DeepSeek V4 Flash scored **82.3 at $0.0236/task** with skills, compared with **82.9 at $0.097** for Haiku 4.5. Tessl priced observed token usage at provider rates. The Flash baseline without skills was 64.1. The article reports rubric-score means and describes a long tail of turns. Per-case equivalence and accepted-request totals are unknown. [June cost comparison](https://tessl.io/blog/same-quality-a-quarter-of-the-cost-should-deepseek-flash-be-your-model-of-choice)
- **Cheaper calibration.** Across about 500 skills and 850 tasks, GLM 5.1 and Sonnet 4.6 agreed **88.5%** of the time on whether a skill helped. Tessl reported roughly **28% lower** total evaluation cost on GLM and switched its default for screening. This tests whether two models agree on a decision about skills. It leaves the execution quality of a specific held-out request open. [Evaluation-model decision](https://tessl.io/blog/why-were-changing-our-default-eval-model)
- **Which version executes the skill matters.** Opus 4.7 and 4.8 both scored **88.1** on instruction following with a skill, while averaging 19.2 and 15.0 turns. In another experiment, the same `agent-gossip-coordinator` skill lifted Kimi K2.5 by 8.0 points and lowered K2.6 by 4.8. The Kimi study used 21 skills and 100 paired scenarios and describes individual skill estimates as noisy. [Opus version comparison](https://tessl.io/blog/ai-coding-agent-accuracy-opus-47-vs-48) · [Kimi version comparison](https://tessl.io/blog/kimi-k26-agent-skills-evaluation)

<a id="skill-transfer"></a>

## Skill Transfer · a strong model’s skill can lower a weaker model’s pass rate

Lan and colleagues compared the same initial skills in tool-using agents, then used separate training and validation cases to adapt the skills for each weaker model. On the **70-case OfficeQA test split**, GPT-5.4 moved from **52.9% without skills to 57.1% with the original skills**. GPT-4.1-mini went from **17.1% to 8.6%** with those same skills. An adapted version recovered 18.6% on the smaller model. Across eight weak-model/benchmark configurations, six scored worse with the original skill than without it. [Version 1, Sections 4.1–4.2 and Table 3](https://arxiv.org/html/2611.18624v1) · [Table 3 in the PDF, page 8](https://arxiv.org/pdf/2611.18624v1#page=8)

On the **150-case DABench test split**, GPT-5.4-mini with its adapted skill and GPT-5.4 with the original skill both reached **86.0%**. The mini model scored 81.3% with the original skill. This matches an aggregate pass rate after a skill revision. The paper does not establish equal case-by-case outcomes or a dollar saving after training and adaptation. The project’s fixed-upstream experiment can test the original-skill comparison as written. [Study and tables](https://arxiv.org/html/2611.18624v1) · [Adaptation and evaluation code](https://github.com/Yifan-Lan/Skill-Transfer)

<a id="swe-skills-bench"></a>

## SWE-Skills-Bench · near-zero average uplift hides reversals on real repositories

The revised October paper pairs **98** public skills with pinned repositories and ten derived requirements each. Four agent–model configurations give **3,920** paired comparisons. The metric is the fraction of executable checks passed. It changed from **76.59% to 76.93%** when the installed skill was explicitly invoked. Of the 98 skills, 92 had no statistically significant effect under the study’s classification. The authors found the same check outcomes in **2,711 pairs**, of which **1,313** passed every check on both arms. With Kimi-K2.6 held constant, 40 skills changed the sign of their effect between Codex and Claude Code. A recommendation may depend on the harness as well as the model and skill. The authors reran infrastructure failures until obtaining clean runs, which limits comparisons of whole-request cost. [Version 2, Sections 3.4 and 4](https://arxiv.org/html/2603.15401v2) · [Benchmark project](https://github.com/ControllableModel/SWE-Skills-Bench)

<a id="webdev"></a>

## WebDev-Skills-Bench · one skill helps one model and hurts two others

Yang and Ding tested 31 public skills across a corpus of 50 projects and 1,000 ordered tasks. The main comparison uses 117 matched skill–project pairs and four models. On `lowdb` with `database-optimizer`, injecting the same skill raised Sonnet 4’s Pass@2 by **33 percentage points**, lowered DeepSeek V4 Flash and Qwen3-Coder-30B-A3B by **22 points each**, and left GPT-5.1 unchanged. This illustrative pair had three seeds. Across all core pairs, average Pass@2 fell 1.3–4.2 points, with the GPT-5.1 interval narrowly including zero. The reported **72–394% overhead is token volume**. DeepSeek’s largest ratio reflects early failures that shortened its no-skill baseline. Skill text was injected, and length-matched irrelevant text was a separate control. The study does not measure optional discovery or a provider bill. Appendix E describes the released derived tables and the omitted per-task raw reports. [Paper, Table 1 and Appendices C and E](https://arxiv.org/html/2608.23067v1)

<a id="tessl-review"></a>

## Tessl code reviews · cheaper tokens can produce a more expensive verified finding

Ten pinned PRs from Tessl’s own monorepo went through a review/fix/review loop with four reviewer models. For one unnamed open-weight model, pricing the baseline’s traffic at the alternative tariff suggested **0.37×** baseline cost. Its actual consumption priced at its own tariff yielded **2.8× the baseline review cost**, with **156 turns vs 42** for GPT-5.6-terra. Its cost per independently graded major or critical finding was **5.0×** baseline. Another model actually cost 0.4× per review but 1.4× per graded major or critical finding. The grader was a fixed model, and the denominator was a finding. The PRs were selected because the production reviewer had already found issues. Competitor identities and invoice-level data are unavailable. This is adjacent evidence about a shared review workflow. [August study, cost decomposition and grading tables](https://tessl.io/blog/cheaper-tokens-bigger-bills-token-price-isnt-agent-cost)

<a id="small-models"></a>

## Agent Skill Framework · a small model can fail before it uses the procedure

Xu and colleagues tested open models on classification and Python programming, including distractor skills. Gemma 3 270M selected the right skill on only **4%** of IMDB cases and near zero on FiNER and InsurBench. The experiments distinguish skill selection, parsing and execution, and reasoning errors. GPU-memory occupancy is expressed in GB·minutes. For a routing skill, this matters at the parent turn too. A small parent may fail to discover the right procedure before the recommended model is involved. That last point is an inference for the pilot. [October revision, Table 3 and error analysis](https://arxiv.org/html/2602.16653v4)

<a id="regressions"></a>

## Why tasks can regress or consume more work after a skill loads

- **SkillTriage.** Dong and colleagues reconstructed paired cases from SkillsBench and SWE-Skills-Bench. They attributed **125 functional failures and 182 efficiency regressions** to individual skills. Of the latter, 114 involved excess procedure, including 67 cases of excess verification. These counts describe the selected cases. Estimating a population failure rate would require a denominator of eligible attempts. [Paper and attribution method](https://arxiv.org/html/2608.11888v1) · [Microsoft Research publication](https://www.microsoft.com/en-us/research/publication/agent-skills-can-be-harmful-an-empirical-study-of-skill-induced-failures-in-llm-agents/)
- **The Regression Tax.** Tank and Nama compared nearly 6,000 office-automation runs across two benchmarks and three model–harness stacks. They counted lost solves and newly solved cases separately. Their analyses include cases where a skill description influenced the agent even without invocation and where following a procedure displaced verification of the output. These mechanisms motivate preserving both task-level verdicts and traces when reading an aggregate improvement. [Study and examples](https://arxiv.org/html/2607.22520v1)
- **Soarr01/skillbench.** A community experiment injected four skills into the system prompt across three Claude Code model tiers. All 12 comparisons reported 25/35 oracle passes in both arms. The CLI’s estimated cost increased for `systematic-debugging` by 40.5% on Opus 4.8 and 26.9% on Haiku 4.5. The fixture emphasizes bug-fixing, and the metric is the oracle-scored subset of a ten-task suite. This is a fixed-injection comparison. [Dated model matrix and limitations](https://github.com/Soarr01/skillbench/blob/main/benchmarks/models-2026-06-28.md) · [Harness and accounting description](https://github.com/Soarr01/skillbench)

<a id="retrieval"></a>

## Which skill the agent sees also changes the measured benefit

- **Vercel tested how agents find Next.js 16 documentation.** On the same suite, 53% of tasks passed without docs, 53% with an available skill, 79% with instructions to invoke it, and 100% with an 8 KB docs index in `AGENTS.md`. With the skill available by default, the agent skipped it in 56% of cases. This experiment varied how documentation reached the agent. [Vercel’s experiment and pass rates](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)

Liu and colleagues moved from supplying a hand-curated skill to retrieving candidates from a pool of about 34,000 real skills. Under the hardest retrieval conditions, pass rates approached the no-skill baseline. With retrieval and query-specific refinement, Claude Opus 4.6 rose from 57.7% to 65.5% on Terminal-Bench 2.0. The intervention changes available guidance with the executing model held fixed. This distinguishes the cost of finding an appropriate skill from the cost of deciding which model should execute it. [Study](https://arxiv.org/html/2604.04323v1) · [Retrieval and refinement code](https://github.com/UCSB-NLP-Chang/Skill-Usage)

<a id="harness-evidence"></a>

## Execution and scoring details that change the comparison

- **Confirm the model actually used.** The AWS Labs HCLS evaluation registered 38 domain skills. Its technical report documents a provenance correction. A Strands CLI argument labelled a run as Sonnet 4.6 while the backend silently selected Sonnet 4.5. Kiro CLI used automatic selection. This is a concrete reason to preserve the observed model alongside the requested one. [AWS Labs technical report, Section 2.3](https://github.com/awslabs/hcls-agent-skills/blob/main/eval/TECHNICAL_REPORT.md)
- **Name the harness and retry policy.** GitHub compared Copilot CLI to vendor harnesses with the executing model held fixed. On SkillsBench, the direction of the resolution difference varied by model family. GitHub reports the best of five runs for benchmarks under 100 instances. Its separate TerminalBench2 cost analysis reran infrastructure failures. Those choices matter when comparing to a protocol that retains its first assigned attempt. [GitHub engineering study and methodology](https://github.blog/ai-and-ml/github-copilot/evaluating-performance-and-efficiency-of-the-github-copilot-agentic-harness-across-models-and-tasks/)
- **Separate price from viability.** PyMC Labs tested five Bayesian modelling tasks, three repeats per condition. A domain skill raised viability from **60% to 93%**, while reported mean cost increased from **$0.43 to $0.71 per run**. Viability required working sampling output and basic convergence. The study also scored quality separately among viable outputs. It varied the skill in one agent and supplies no cross-tier price comparison. [Experiment, Tables 4 and cost/efficiency results](https://www.pymc-labs.com/blog-posts/improving-ai-agent-performance-with-domain-skills)
