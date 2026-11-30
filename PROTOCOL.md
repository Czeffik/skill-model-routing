# Redis routing experiment

Can the least expensive passing Codex configuration do the work? Does starting elsewhere and discovering that recommendation still save money per accepted answer? A recommendation applies to the pinned skill, workload, tool version, model, reasoning effort and price basis in one batch.

## 1. Calibrate and freeze

The pilot uses four text-advice cases from Redis. IDs 1 and 2 cover profile caching and unique membership. Reserve IDs 3 and 4 (leaderboard ranking and key cleanup) for evaluation. All four exercise key naming. Repetitions measure variability on these prompts. Two held-out cases cannot establish a reliable rate for the general Redis workload. Published upstream results inform workload selection only. [Workload and pinned sources](pilot/workload/README.md)

Run the target skill directly at low reasoning effort on GPT-6.2 Astra, GPT-6.2 Sol, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Astra, GPT-6 Sol and GPT-6 Luna. Each model gets the same three requests, alternating cases 1 and 2 in a 2:1 mix. This is three attempts per model, 21 physical sessions. See the [dated configurations and prices](pilot/config.json).

The threshold is **three accepted answers out of three**, each meeting all five upstream expectations. Verify the observed configuration and skill use. Among qualifying configurations, freeze the one with the lowest whole-team USD per pass. Use the model ID to break an exact tie. An incomplete comparison or an empty qualifying set yields no recommendation. Keep this choice, version and pricing fixed during evaluation.

## 2. Compare the user paths

The seven model names are **starting models**. One recommendation applies to the pinned skill and tool across all seven starts. Run each held-out request with the same tools, upstream skill, inputs and grading criteria. The held-out requests name neither skill. Discovery and any handoff happen in the conversation.

| Condition | Installed skills and mapping | What it measures |
|---|---|---|
| Ordinary (A or B) | Target skill only | Cost and success at each start. The winner's ordinary sessions also serve as the direct recommended baseline B. |
| C-absent | Target and router. The recommendation file has an empty mapping. | Cost of discovering the skill, checking the mapping and completing the task locally. |
| C-present | Same installation, with the frozen entry in the mapping. | Cost of respecting the recommendation, staying when the start matches or handing off when it differs. |

Each condition and starting model gets the same three Redis requests, alternating held-out cases 3 and 4 in a 2:1 mix. This yields **42 routed requests** (seven starts × two recommendation states × three attempts) and **21 ordinary baselines**. Keeping the router in both C arms isolates the effect of supplying the entry. Comparing C-present to ordinary measures the saving for a user enabling the whole mechanism. Comparing each ordinary start to B measures direct model selection. B is counted once.

Two extra no-skill controls each run in all three conditions. Arithmetic starts on the winner. Alphabetization starts on the first different model in the configured list. Report these six controls separately from the Redis workload. With successful calibration the full schedule has **21 + 42 + 21 + 6 = 90 top-level requests**. A child or an internal retry adds calls and cost to its original request.

Each attempt starts a fresh CLI session. Rotate the first model and the order of conditions across repetitions to vary their exposure to previously used prefixes. Run the three conditions in sweeps across models. A fresh chat cannot establish that the provider cache was cold. Three attempts on two prompts give a descriptive comparison for this workload.

## 3. Grade and account

Grade the final answer against each expectation with a quote or artifact reference. Any confirmed failure yields fail. Incomplete evidence yields unverified. A pass requires successful completion and all criteria met. Inspect routing separately using the ordered parent trace, spawn arguments, linked child rollouts, model and effort settings. Distinguish a visible skill in the catalog from an actual load. Record an ordinary fallback, bypass, wrong target, wrong configuration and unavailable evidence explicitly. For a no-skill control, a routing hit requires evidence that the router checked first and the agent continued without loading a target or delegating. A correct answer after a bypass still passes the task.

Use one row per physical attempt, including failures, corrections and timeouts. Never silently replace a run. Record wall time to completion, input, cached input and output tokens, and the sum of parent and child cost. Reconcile unique response usage with each thread before pricing it. Reasoning tokens are already part of output. Missing team coverage or an unsupported billing condition leaves total USD unknown. Use dated Standard API-equivalent prices for all seven models. Account charges depend on the billing arrangement. [Tariff and model-specific sources](pilot/config.json)

Report task passes / all attempts, routing verdicts, latency and tokens separately. Cost per accepted task is **the cost of every attempt in the group / number of passes**. Zero passes or incomplete group cost leaves this value undefined. Compare Redis and controls separately. Show calibration and evaluation spend separately. Serving estimates come from the physical request rows. A later deployment can amortize calibration and evaluation over its own traffic volume.

Record a cache read when any response in the attempt has cached input tokens. Report hits / attempts with known status, the share of all input tokens read from cache and the maximum observed input size of a single response across the team. The maximum measures the context actually submitted to the model. Reprice the same input and output at full input rates as a sensitivity check. Choose the recommendation using estimated cost at observed cache usage. Report total estimated cost for each attempt, condition, phase and the batch.

For these models, requesting explicit cache mode without setting breakpoints disables cache reads and writes in the Responses API. We found no supported setting in the tested Codex CLI build that applies this policy to the parent and every child. Leave native caching in place across all arms. The checked CLI exposes aggregate cache writes. When a response has writes and the trace omits the billed retention period, its observed-cost estimate remains unknown. Fixed-traffic repricing remains possible when input and output are complete. It cannot estimate how a cache-disabled session would change its latency or token counts. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference)

## Scope of inference

This pilot tests a new, single-turn Codex CLI conversation. After verifying the basic path, preregister a two-turn case with a user-supplied constraint in the first turn and grade whether it survives the handoff. Repeat the experiment in Claude Code with its own model catalog, client evidence, calibration and prices. Verify Cursor and Grok Build capabilities independently before adding them. The Supabase slow-query workload is a candidate for a subsequent test of actions and final database state. [Supabase case](https://github.com/supabase/evals/tree/main/evals/benchmark/resolve-performance-001-slow-query-cpu-spike)

Skilldrop maps skills to tiers, MulmoTerminal evaluates tiers, and the OpenCode plugin runs a skill in a child session. Tessl measures performance across models and Manuele-T measures delegation overhead. The earlier research-topic pilot supplies the accounting and evidence precedents. Its prompt explicitly requested delegation and fixed the coordinator. Here, discovery and the cost of returning an accepted answer are measured in the same attempt. [Skilldrop](https://github.com/sananthanarayan/skilldrop/blob/main/MODEL-ROUTING.md) · [MulmoTerminal](https://github.com/receptron/mulmoterminal/pull/3456) · [OpenCode](https://github.com/jmrona/opencode-plugins/tree/main/skill-model-router) · [Tessl](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47) · [Delegation experiments](https://github.com/Manuele-T/claude-model-router) · [research-topic](https://github.com/Czeffik/ai-config/blob/017ab317c832dbf8d93831369aa5a40db4c071e4/documentation/research-topic-evals.md)
