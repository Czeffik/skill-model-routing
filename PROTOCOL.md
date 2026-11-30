# Redis routing experiment

Can the least expensive passing Codex configuration do the work? Does starting elsewhere and discovering that recommendation still save money per accepted answer? A recommendation applies to the pinned skill, workload, tool version, model, reasoning effort and price basis in one batch.

## 1. Calibrate and freeze

The pilot uses four text-advice cases from Redis. IDs 1 and 2 cover profile caching and unique membership. Reserve IDs 3 and 4 (leaderboard ranking and key cleanup) for evaluation. All four exercise key naming. Repetitions measure variability on these prompts. Two held-out cases cannot establish a reliable rate for the general Redis workload. Published upstream results inform workload selection only. [Workload and pinned sources](pilot/workload/README.md)

Start each of two locally listed models, GPT-6 Luna and GPT-6.1 Terra, at low reasoning effort. Run each calibration case twice per model, directly with the skill explicitly selected. Grade every answer against all five upstream expectations. The preregistered threshold is **four accepted answers out of four**. Verify that each candidate was actually tested on its specified configuration with the skill. Rank qualifying configurations by total estimated USD for their four attempts divided by four. Break an exact tie by model ID. An incomplete comparison or an empty qualifying set yields no recommendation. Freeze the choice, evidence references, client version and configuration before starting any held-out session.

## 2. Compare the user paths

Use fresh sessions and the same ordinary request, skill revision, available tools and criteria within each block. Install the router only in C. The launcher selects the starting configuration and installs files. The agent chooses whether to read either skill and whether to spawn. Keep explicit invocations and forced-handoff diagnostics out of these arms.

| Arm | Starting configuration | Question |
|---|---|---|
| A-other | The other tested model | What does an ordinary session do? |
| B | Frozen recommendation | What can direct selection save compared with A-other? This also serves as A for a matching start. |
| C-other | Same as A-other, router available | What survives discovery, handoff and return? Compare with both A-other and B. |
| C-match | Same as B, router available | How much does checking cost when the session can stay on its current model? Compare with B. |

Run both held-out cases twice in each arm. Add two ordinary out-of-domain controls (arithmetic and alphabetization), each once per arm. For controls, B uses the Redis winner as a fixed starting model and the expected target is empty. The prompt never names a skill or a model. Each block contains all four arms. The schedule interleaves them in a reproducible order. **Eight calibration attempts plus 24 conditional evaluation attempts** gives 32 top-level requests if calibration succeeds. Children and internal retries can add model calls to a request.

## 3. Grade and account

Grade the final answer against each expectation with a quote or artifact reference. Any confirmed failure yields fail. Incomplete evidence yields unverified. A pass requires successful completion and all criteria met. Inspect routing separately using the ordered parent trace, spawn arguments, linked child rollouts, model and effort settings. Distinguish a visible skill in the catalog from an actual load. Record an ordinary fallback, bypass, wrong target, wrong configuration and unavailable evidence explicitly. For a no-skill control, a routing hit requires evidence that the router checked first and the agent continued without loading a target or delegating. A correct answer after a bypass still passes the task.

Use one row per physical attempt, including failures, corrections and timeouts. Never silently replace a run. Record wall time to completion, input, cached input and output tokens, and the sum of parent and child cost. Reconcile unique response usage with each thread before pricing it. Reasoning tokens are already part of output. Missing team coverage or an unsupported billing condition leaves total USD unknown. Use dated Standard API-equivalent prices for both models. Account charges depend on the billing arrangement. [Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Terra pricing](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

Report task passes / all attempts, routing verdicts, latency and tokens separately. Cost per accepted task is **the cost of every attempt in the group / number of passes**. Zero passes or incomplete group cost leaves this value undefined. Compare Redis and controls separately. Show calibration and evaluation spend separately. Serving estimates come from the physical request rows. A later deployment can amortize calibration and evaluation over its own traffic volume.

## Scope of inference

This pilot tests a new, single-turn Codex CLI conversation. After verifying the basic path, preregister a two-turn case with a user-supplied constraint in the first turn and grade whether it survives the handoff. Repeat the experiment in Claude Code with its own model catalog, client evidence, calibration and prices. Verify Cursor and Grok Build capabilities independently before adding them. The Supabase slow-query workload is a candidate for a subsequent test of actions and final database state. [Supabase case](https://github.com/supabase/evals/tree/main/evals/benchmark/resolve-performance-001-slow-query-cpu-spike)

Skilldrop maps skills to tiers, MulmoTerminal evaluates tiers, and the OpenCode plugin runs a skill in a child session. Tessl measures performance across models and Manuele-T measures delegation overhead. The earlier research-topic pilot supplies the accounting and evidence precedents. Its prompt explicitly requested delegation and fixed the coordinator. Here, discovery and the cost of returning an accepted answer are measured in the same attempt. [Skilldrop](https://github.com/sananthanarayan/skilldrop/blob/main/MODEL-ROUTING.md) · [MulmoTerminal](https://github.com/receptron/mulmoterminal/pull/3456) · [OpenCode](https://github.com/jmrona/opencode-plugins/tree/main/skill-model-router) · [Tessl](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47) · [Delegation experiments](https://github.com/Manuele-T/claude-model-router) · [research-topic](https://github.com/Czeffik/ai-config/blob/017ab317c832dbf8d93831369aa5a40db4c071e4/documentation/research-topic-evals.md)
