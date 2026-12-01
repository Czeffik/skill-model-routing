# What model routers have actually achieved

Reviewed on 1 December 2026. These studies cover four distinct decisions a system can make. It can select a model before seeing an answer, start cheaply and escalate, switch models between agent turns, or change the model and its generation budget together. The results below come from the cited authors. Each comparison states what counted as success and what the reported cost covered.

<a id="jev-routing"></a>

## Does Jev predict which model will succeed?

**SeLMRoute** tested two ways to use Jev on the same five LLMRouterBench folds. When Jev chose from anonymized model profiles, the selected models' answers reached **68.78%** mean accuracy across datasets. When Jev answered 16 questions about each request and a CatBoost predictor learned from the candidates' recorded outcomes, accuracy reached **72.57%** (paired difference 3.79 percentage points, 95% interval 2.69–4.95). In a separate 13-model cost experiment, none of five splits met the authors' criterion for spending less at GPT-5 accuracy. The Apache-2.0 implementation supplies frozen features for offline reproduction and supports Laya as an open-weight alternative for new requests. [Paired comparison, §4.5](https://arxiv.org/html/2609.34736v1#S4.SS5) · [Cost test, §4.11](https://arxiv.org/html/2609.34736v1#S4.SS11) · [Code, frozen inputs and trained routers](https://github.com/Indigma-Innovations/SeLMRoute)

**TokenTrim** tested whether Jev's difficulty estimate helped once a router already knew how candidate models performed on similar requests. On 5,835 held-out queries across eight datasets and 13 models, both versions reached **62.4%** accuracy to one decimal place. The selected models' stored answer costs per 1,000 queries were **$26.73 with Jev and $26.69 without it**. The project reports about $0.13 separately for the live Jev calls across the evaluation set. This comparison isolates the value of the added difficulty signal on that workload. [Apache-2.0 implementation and ablation table](https://github.com/TokenTrim/jev-routing-experiment/blob/bf088479c73220102f8bacd6b69d34021ca34e2e/README.md) · [With Jev](https://github.com/TokenTrim/jev-routing-experiment/blob/bf088479c73220102f8bacd6b69d34021ca34e2e/results/llmrb_report_jev.json) · [Without Jev](https://github.com/TokenTrim/jev-routing-experiment/blob/bf088479c73220102f8bacd6b69d34021ca34e2e/results/llmrb_report_nojev.json)

**Fast Models, Slow Evidence** tested zero-shot selection on 400 balanced RouterBench examples. Half could be answered correctly by the cheaper model, and half required GPT-4. Jev 1.13.0 chose the cheap tier 99.5% of the time and selected the correct tier on **50%**, tying a constant choice. A different experiment, **TRIAGE**, gave Jev the cheaper model's answer before deciding whether to escalate. Across three pairs, its ability to rank wrong answers rose from AUROC 0.60–0.68 with the prompt alone to 0.90–0.96 with the answer. That policy must pay for the first answer even when it escalates. [Zero-shot evaluation, §5](https://arxiv.org/html/2610.02267v1#S5) · [TRIAGE, Table 3](https://arxiv.org/html/2611.01174v1#S5.SS4)

For this pilot, the open question is whether the wording of a request provides useful information **within a skill** after calibration has already identified a qualifying model. A comparison with the frozen per-skill recommendation on the same held-out requests would isolate that additional decision if both policies use the same execution path and effort. The relevant outcomes are accepted artifacts, observed routes, and the cost of all attempts (including Jev and any parent or child) per accepted request. Each profile has only three distinct calibration requests, which limits how reliably a predictor can learn where a model will fail. [Coding-agent measurements](field-implementations.md#jev-codex) · [Pilot protocol](../PROTOCOL.md)

<a id="twinrouterbench"></a>

## TwinRouterBench — verified software fixes, with and without routing

The authors ran mini-swe-agent on the same 100 held-out SWE-bench Verified issues under four policies. Their published list contains 82 Django and 18 Astropy issues and is disjoint from their static SWE training cases. It is a nonrandom subset. Table 3 reports both an actual API-cost column and a separate leaderboard bill that adds a hypothetical $0.60 for each unresolved case. The API-cost column gives the following comparison. [Paper v5, §6.2 and Table 3](https://arxiv.org/html/2605.18859v5#S6.SS2) · [Benchmark, scorer and leaderboard list](https://github.com/CommonstackAI/TwinRouterBench)

| Policy on the same 100 issues | Resolved | Reported API cost |
|---|---:|---:|
| Opus 4.6 throughout | 74 | $54.73 |
| UncommonRoute, trained | 75 | $25.66 |
| UncommonRoute, rule-based | 73 | $172.56 |
| SR-KNN | 75 | $55.61 |

The trained policy cut reported API cost by 53.1% against Opus. The rule-based variant spent over three times the Opus total and resolved one fewer issue. The two routers at 75/100 also illustrate the difference between equal **counts** and equal cost. Those counts alone do not identify which issues both resolved. [Table 3](https://arxiv.org/html/2605.18859v5#S6.SS2)

The same paper documents a paired outcome for one named issue, `sympy__sympy-12096`. Both an all-high trajectory and a verified mixed-tier trajectory resolve it. The 13-step cost reconstruction is $0.0953 versus $0.0576, a 39.6% reduction. The last step’s output tokens are estimated. This is a worked example with a verified tier assignment. It establishes a shared functional verdict for one issue. The paper does not establish byte-identical patches or a router’s ability to predict that assignment prospectively. [Appendix A.10, Table A9](https://arxiv.org/html/2605.18859v5#A1.SS10)

<a id="applied-compute"></a>

## Applied Compute — one model choice for a complete coding issue

The team generated three patch attempts per issue with each of Nemotron 3 Ultra, GPT-5.5 and Claude Opus 4.7. It chose training labels by observed test success, breaking ties using average cost. Its Qwen-based router reads the issue, repository context and a capability description derived from training data before selecting a backend. On held-out issues the authors report about 76% pass, roughly GPT-5.5’s level, at about 25% lower cost. The article does not break out the router’s own inference cost for this comparison. [Applied Compute’s experiment and training procedure](https://www.appliedcompute.com/research/training-an-agentic-router)

The article separately gives an oracle score of 0.890 on 497 issues versus 0.834 for always-Opus, using the mean pass score across attempts. The oracle inspects outcomes when choosing. That 0.890 belongs to the retrospective analysis. The prospective decision maps an issue to a model, whereas this pilot freezes one recommendation for a skill across distinct requests. [Oracle labels, baselines and held-out evaluation](https://www.appliedcompute.com/research/training-an-agentic-router)

<a id="code-router-bench"></a>

## ACRouter and CodeRouterBench — specialization inside “coding”

Zhou and colleagues tested eight models on different kinds of programming work. Their reported scores show why a single “coding” label can obscure important differences. GLM-5 scored 47.2% on algorithm design against 25.4% for Opus 4.6. Qwen3-Max scored 82.7% on test generation against 39.2% for Opus. ACRouter uses a verifier and stores feedback from previous tasks. Table 12 reports 49.98% average performance at $13.21 for ACRouter on 2,919 single-turn tasks, versus 43.83% at $34.02 for always-Opus. The quality metric averages execution-graded dimensions. The cost includes backend and router tokens at the paper’s rates. Pool composition, feedback from previous cases and access to a verifier all matter when comparing this with a frozen skill mapping. [Paper v3, §§3–4 and Appendix D.6](https://arxiv.org/html/2606.22902v3)

<a id="switchyard"></a>

## LangChain and NVIDIA NeMo Switchyard — what the judge costs

LangChain tested an escalation policy on 145 multi-step tasks in support, incident investigation and workflow automation. The agent starts on Nemotron 3.5 Lightning and moves to Claude Opus 4.8 after two consecutive negative judge verdicts. The authors report average run costs of $11.45 for Opus alone, $3.00 with escalation and $0.72 for Nemotron alone. Accuracy was 86.0%, 80.0% and 77.7%, respectively. The judge accounted for 21.2% of routed spend. Cached input was priced at its discounted rate. [LangChain’s evaluation and costs](https://www.langchain.com/blog/switchyard-agent-routing-benchmark) · [Switchyard implementation](https://github.com/NVIDIA-NeMo/Switchyard)

Against Opus the routed policy saved 74% and lost six percentage points. Against Nemotron it cost about 4.2 times as much and gained 2.3 points, smaller than the authors’ reported run variation of about 2.7 points. This benchmark gives a reason to compare against both direct endpoints and charge every judging turn. [Run variation and cheap-model comparison](https://www.langchain.com/blog/switchyard-agent-routing-benchmark)

<a id="stateful-agents"></a>

## Whose turn is it? — a low token price can buy many more calls

On SpreadsheetBench 2, Haiku 4.5 averaged about 41 calls and 1.6 million input tokens per workbook conversation. GPT-5.6 Sol took about 25 calls and 0.9 million input tokens. Haiku’s input price was one fifth of Sol’s. The authors report $0.37 per task and 16.4% passes for Haiku against $1.18 and 27.1% for Sol. GPT-5.6 Luna took 26 calls, cost $0.19 and passed 6.3 percentage points more often than Haiku. The overall cheaper **attempt** in this example also produced more completed work. On shorter SheetCopilot sessions the Sol-to-Haiku per-task cost ratio was 6.8, compared with 3.2 on SpreadsheetBench 2. The benchmarks also differ in workbook size and domain. [Study v1, §4.3 and Figure 3](https://arxiv.org/html/2610.19292v1#S4.SS3)

Including the previous turns in the router’s input raised SheetCopilot pass rate from 25.0% to 28.3% at similar aggregate offload rates. For the Opus high/low pair, where the authors have exact routed costs, the history-aware router cost $0.369 per task on SheetCopilot against $0.365 for high effort throughout. On SpreadsheetBench 2 the corresponding values were $2.080 and $2.009. Their accounting distinguishes router calls from input that loses trajectory-cache reuse after switching. These are multi-turn workbook results. [§§4.1–4.4](https://arxiv.org/html/2610.19292v1#S4)

<a id="switchcraft"></a>

## Microsoft Switchcraft — selecting a model for a tool call

Switchcraft learns which candidate models can make a correct tool call. It can also abstain. In the October 2026 revision, Table 3 compares the DistilBERT router with GPT-5.3-chat on 9,746 held-out queries drawn from five training-distribution benchmarks. The router obtained 78.27% **answer accuracy** against 75.63% and cost 59% less per query by the authors’ API accounting. Its separate 86.40% **routing accuracy** credits correctly abstaining on queries that defeat every model. An abstention costs zero in the reported backend-cost metric. These scores assess function-call correctness at a decision point. A full coding task may require many such decisions. [Paper v2, Table 3 and §4.3](https://arxiv.org/html/2605.07112v2) · [Microsoft Research project](https://www.microsoft.com/en-us/research/project/switchcraft-model-routing-for-agentic-ai/)

<a id="frugalgpt"></a>

## FrugalGPT — lower cost at a fixed benchmark accuracy

Chen, Zaharia and Zou learned a sequence of API calls and thresholds for accepting intermediate answers. Table 2 of the published paper reports **98.3% lower cost** to reach GPT-4’s accuracy on HEADLINES, a four-way financial-news classification task ($33.1 versus $0.6, rounded). The published table also reports 73.3% savings for legal-sentence classification versus GPT-4, 59.2% for CoQA versus GPT-3, 75.4% for AGNEWS versus GPT-4, and 52.3% for SciQ versus GPT-3. Each dataset was split 50/50 for training and testing. The endpoints depend on the study’s historical costs and the distribution used to fit each cascade. Matching a classification accuracy leaves room for different mistakes on individual examples. [Published paper, §4 and Table 2, p. 8](https://lingjiaochen.com/papers/2024_FrugalGPT_TMLR.pdf#page=8) · [2023 preprint, Table 3](https://arxiv.org/html/2305.05176v1#S4) · [Stanford implementation](https://github.com/stanford-futuredata/FrugalGPT)

<a id="routellm"></a>

## RouteLLM — selection before generation, with a quality target

Ong and colleagues trained selectors using preference comparisons and augmented labels. Their standard pair was GPT-4-1106-preview and Mixtral-8x7B-Instruct. Table 6 estimates savings factors of 3.66 on MT Bench at 95% of the GPT-4 quality score, 1.41 on MMLU at 92%, and 1.49 on GSM8K at 87%. The estimate uses strong-model call share because GPT-4 dominated their pricing assumption. The paper separately profiles the cost of serving the router. Training on Arena preferences alone performed poorly on MMLU and GSM8K. Adding in-domain data or judge labels improved the results. A 95% quality target explicitly tolerates a score decrease. [ICLR paper, §§5.3–5.4 and Table 6](https://arxiv.org/html/2406.18665v4) · [LMSYS implementation and supported model pair](https://github.com/lm-sys/RouteLLM)

<a id="hybridllm"></a>

## Hybrid LLM — how a transfer test can fail

Ding and colleagues used a learned difficulty predictor to send each query to one of two models. In the MixInstruct evaluations they report up to 40% fewer large-model calls at comparable measured response quality. Their “cost advantage” is the fraction sent to the smaller model. An invoice would also need the smaller calls, input and output lengths, and router cost. In §4.7 a change in model pair weakened transfer as the relative quality gaps of the old and new pairs became less correlated. This is a reason to reevaluate a tier recommendation when the actual models behind it change. [ICLR paper, §§4.2–4.7](https://arxiv.org/html/2404.14618) · [Microsoft code repository covering Hybrid LLM and BEST-Route](https://github.com/microsoft/best-route-llm)

<a id="llmrouterbench"></a>

## LLMRouterBench — a fixed model is a serious baseline

Li and colleagues assembled over 400,000 records from 21 datasets and 33 models across two evaluation settings. The cost–quality comparison uses 13 flagship models and ten datasets. The best single model is selected in hindsight by mean accuracy across datasets. The lowest-cost qualifying configuration of a router must reach that accuracy to register a saving. The best reported reduction against GPT-5 is 31.7%, while several approaches fail this test. The tested commercial OpenRouter configuration scored 24.7% lower **relative to GPT-5** and used a different, platform-defined candidate pool. Its result bundles selection policy and candidate availability. [ACL Findings paper, §4.2.2 and Figure 7](https://aclanthology.org/2026.findings-acl.1881.pdf#page=8) · [Metric definitions](https://arxiv.org/html/2601.07206v1#S3.SS4) · [Dataset and implementations](https://github.com/ynulihao/LLMRouterBench)

<a id="routerbench"></a>

## RouterBench — the gap between a feasible choice and an oracle

Hu and colleagues published over 405,000 recorded inference outcomes. These support offline comparisons of many routing policies on the same model outputs. The oracle observes each candidate’s quality and selects the cheapest tied winner. The “zero router” uses a probabilistic mixture of models on the cost–quality frontier without observing the prompt. Beating that mixture tests whether the prompt-based decision adds information. Neither comparator predicts what a new agent will do after seeing an error in a live workspace. [Paper, §§3–5](https://arxiv.org/html/2403.12031v2) · [Benchmark implementation and data links](https://github.com/withmartian/routerbench)

<a id="cascade-routing"></a>

## Cascade routing — when the backup model can see a test result

Dekoninck, Baader and Vechev combine choosing the first model with deciding which model to call next after seeing an answer. Their SWE-bench Verified analysis reuses leaderboard logs, treats time in seconds as cost, and allows the policy to inspect ground-truth test outcomes after a candidate patch. With weak pre-answer estimates based on issue length and repository, ordinary routing failed to beat the trivial baseline. Cascade routing benefits from the strong post-answer signal. A participant in this pilot does not see the hidden acceptance suite, and the SWE-bench result uses elapsed time as its economic metric. [ICML paper](https://proceedings.mlr.press/v267/dekoninck25a.html) · [Evaluation assumptions in §5 and Appendix D](https://arxiv.org/html/2410.10347) · [Implementation](https://github.com/eth-sri/cascade-routing)

<a id="route-anything"></a>

## Route Anything — the decision can cost more than the attempt

The authors replayed released CodeRouterBench outcomes and asked DeepSeek-v4-pro to predict whether cheaper models would pass hidden tests. In a forecast experiment with 600 probing and 600 test tasks, the predicted pass signals had test AUROC of 0.541 for Qwen3-Max and 0.618 for Kimi-K2.5. At list prices the forecaster cost more than the attempt it could save in **22 of 24 evaluated states**. This compares information cost with the value of an avoided attempt. It is a benchmark-based calculation at the specified tariff, separate from a live parent-and-child bill. [November 2026 preprint, Appendix C, “Buying routing information”](https://arxiv.org/html/2611.05275v1) · [Authors’ reproduction notes and missing-data caveats](https://github.com/InfRec-Cardinal/route-anything/blob/main/docs/reproduction-september-2026.md)

<a id="more-routing-methods"></a>

## Additional approaches, implementations and benchmarks

| Approach | What changes for a request | Connection to the pilot and source |
|---|---|---|
| AutoMix, NeurIPS 2024 | A few-shot verifier estimates the reliability of an intermediate answer. A policy accounts for noisy confidence before escalating. | An acceptance signal that is available at run time can trigger additional calls. [Paper](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ecda225cb187b40ea8edc1f46b03ffda-Abstract-Conference.html) · [Code](https://github.com/automix-llm/automix) |
| BEST-Route, 2025 | The router chooses both a model and a number of sampled responses. | Table 2 reports a 20% cost reduction and a 0.50% improvement in response quality versus always-GPT-4o after adding Codestral-22b on coding queries. The paper uses an armoRM reward score. This result measures judged response quality. [Paper, §§4–5 and Table 2](https://arxiv.org/html/2506.22716) · [Microsoft code](https://github.com/microsoft/best-route-llm) |
| R2-Router, ICML 2026 | Routes among combinations of candidate model and output-length budget. | Two configurations of the same model can occupy different places on a cost–quality curve. Output limits and a harness’s reasoning-effort settings are distinct controls. [Paper](https://proceedings.mlr.press/v306/xue26h.html) |
| Router-R1, NeurIPS 2025 | An LLM alternates reasoning, model calls and integration of returned answers. Evaluated on seven QA benchmarks. | Each downstream call belongs to the same parent query. [Paper](https://proceedings.neurips.cc/paper_files/paper/2025/hash/ceaa137fce916aba5c65fceb1309088b-Abstract-Conference.html) · [Implementation](https://github.com/ulab-uiuc/Router-R1) |
| MasRouter, ACL 2025 | Selects a collaboration mode, assigns roles and then selects LLMs for those roles. | The additional agents and their communication change the unit of cost. [Paper](https://aclanthology.org/2025.acl-long.757/) |
| MeterRouter, November 2026 preprint | Uses the caller’s budget to select roles, models and links between agents while building a team. | The budget influences both model assignment and when the team stops expanding. [Paper](https://arxiv.org/abs/2611.34327) |
| CARROT and SPROUT, 2025 | Estimates quality and cost per candidate and per query. SPROUT supplies model outcomes for studying the trade-off. | An explicit cost prediction can account for varying response lengths. [Paper](https://arxiv.org/abs/2502.03261) |
| IRT-Router, ACL 2025 | Uses item response theory to relate model capabilities to query characteristics. | One way to learn difficulty and capability jointly when a human-written label is too coarse. [Paper](https://aclanthology.org/2025.acl-long.761/) |
| GraphRouter, ICLR 2025 | Predicts a model’s cost and effectiveness from a graph of tasks, queries and models. | Few-shot evidence can be attached to a new model without refitting the whole router. [Paper](https://proceedings.iclr.cc/paper_files/paper/2025/hash/41b6674c28a9b93ec8d22a53ca25bc3b-Abstract-Conference.html) |
| UniRoute | Predicts suitability for candidate models absent during router training. | Tests updating a model catalog. The paper evaluates more than 30 unseen models. [Paper](https://arxiv.org/abs/2502.08773v2) |
| EmbedLLM, ICLR 2025 | Learns model representations for downstream applications including routing. | A learned model profile is an alternative input to the selection decision. [Paper](https://proceedings.iclr.cc/paper_files/paper/2025/hash/bf5e4b85d203481d6e37bd32d9600162-Abstract-Conference.html) |
| Zooter | Uses training-time reward judgments to learn a query-to-expert selector. | Matching a task to a particular strength can matter even for models in a similar tier. [Paper](https://arxiv.org/abs/2311.08692) |
| Avengers-Pro, 2025 | Clusters queries and selects a model by a weighted performance and efficiency score. | Its authors report 27% lower cost at comparable mean accuracy to GPT-5-medium across six benchmarks and eight candidates. [Paper](https://arxiv.org/abs/2508.12631) |
| RouterArena | Evaluates routers across domains and difficulty levels and compares quality, cost, latency and robustness. | Router rankings depend on the metrics used and the candidate pool available to each. [Paper](https://arxiv.org/abs/2510.00202) |
| LLMRouter and xRouteBench, 2026 | A common library and replay framework for more than 16 routing methods, including single-turn, multi-turn and personalized routers. | Relevant for comparing policies against a stable bank of previously observed outcomes. [Paper](https://arxiv.org/abs/2608.06867) · [Library](https://github.com/ulab-uiuc/LLMRouter) · [Dataset](https://huggingface.co/datasets/ulab-ai/xRouteBench) |

The closest comparison to this repository’s primary endpoint is a complete issue whose final patch passes tests. A classifier can match average accuracy by changing which questions it gets right. A tool-call router can improve argument selection while leaving downstream recovery unmeasured. A coding router can pass a different set of issues at the same aggregate rate. Checking the same held-out requests, their individual acceptance verdicts and the total cost of every attempt makes those differences visible. [Pilot protocol](../PROTOCOL.md)
