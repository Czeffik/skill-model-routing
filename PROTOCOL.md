# Coding skill routing experiment

Does a recommendation lower the cost per accepted coding request when an agent starts on a different model? Run one batch for `typescript-advanced-types` and another for `test-driven-development`. Each batch tests one skill, its preregistered requests and the configured client, effort and prices. Each top-level user request contributes one task verdict. Child sessions and internal retries belong to that request.

## Calibrate and freeze each profile independently

Run each of the three distinct calibration requests once on each of the seven configured models at low effort. The user message starts with the explicit target skill invocation. Every session starts in a fresh writable project. Rotate the first model across cases. Store the exact message, starter, required output, checks, model and skill revision in the saved plan. The checked-in manifests assign three other requests to held-out evaluation. [Workloads](pilot/workload/README.md) · [Models and tariff](pilot/config.json)

A configuration qualifies with **three accepted requests out of three**. Establish direct target use, the requested model and effort, and the same client version across calibration. All 21 attempts need determinate task results and confirmed direct routing. Every qualifying configuration needs complete priceable team usage. Rank by total cost of its three attempts divided by passes, using model ID to break an exact tie. A completed calibration with no qualifying model ends that profile. Missing required evidence leaves calibration incomplete.

Freeze the selected model, effort, skill revision and the records that determined the decision. Input signatures cover the skill and license, prompts, starters, controls, grader and toolchain, router, protocol, model catalog and prices. Calibration evidence includes the plan, captured files, machine grades, reviews, client evidence and available traces and rollouts. Resume and evaluation check the saved inputs. Use independent directories and freezes for the two profiles.

## Compare the user paths

Give the three held-out requests verbatim. Each starting model sees the same three requests in each condition. Keep all assigned rows when evaluating outcomes, including bypasses and incorrect handoffs.

| Condition | Participant skill catalog and mapping | Expected path |
|---|---|---|
| Ordinary, A or B | Target skill only | Complete at the assigned start. The recommended start also supplies the direct baseline B. |
| C-absent | Target and router, empty mapping | Router first, look up the applicable skill, then complete locally. |
| C-present | Same skill installation, mapping with the frozen entry for this profile | Router first and look up the target. Stay on a matching start or delegate to the recommended model and effort, then use the returned result. |

Rotate the starting model and condition order across cases. Keep B once in the request count. Two additional neutral requests each run once under ordinary, C-absent and C-present. Count chairs at the winner. Sort names at the first different configured start. In the routed arms these controls expect the router first and completion without loading a target or delegating. Grade the entire response as the requested integer or JSON string array. Report control quality and route separately from coding cases.

| Assignment per profile | Requests |
|---|---:|
| Seven models × three calibration cases | 21 |
| Seven starts × three ordinary held-out cases | 21 |
| Seven starts × three held-out cases × two routed conditions | 42 |
| Two neutral controls × three conditions | 6 |

The conditional total is 21 requests per profile that stops at calibration and 90 per profile that qualifies. Across both profiles it is **42, 111 or 180** if zero, one or two qualify. Each task is observed once per start and condition. Interpret differences for these requests.

## Determine task quality from the delivered artifact

Collect regular files from declared locations before the disposable workspace is removed. Verify the initial and final skill and mapping hashes. Keep partial captures, the completion state and any unverified result. Hidden tests, reference solutions, graders and evidence stay outside the task project. A client's workspace write sandbox can still permit host reads. Audit parent and child traces for access to private experiment material. Record a demonstrated exposure with a citation in `review.json`. The comparison then records the task as unverified.

Run each verifier offline in a fresh OS-sandboxed process with a clean environment, disposable writes, a deadline, resource limits and bounded output. TypeScript acceptance compiles the exported type against fixed strict assertions and expected negative diagnostics. Python acceptance runs the hidden standard-library tests against the captured module and checks their identities, count and outcomes. A completed attempt passes when all required checks run and pass. An invalid or confirmed missing deliverable, a failed assertion, or a confirmed participant error fails. A missing capture, interruption, participant timeout, verifier timeout, unavailable verifier or incomplete suite leaves an unverified result. Record the specific reason. An empty final message is compatible with a passing coding delivery.

Before spending on a batch, the offline verifier controls exercise the unchanged starter, reference, different passing implementation, designated mutants and an unavailable verifier. A mutant must fail its intended check. These local runs establish evidence about the graders and are excluded from model results and spend.

## Observe routing and TDD

Keep route and process observations in `review.json` with citations to the ordered client trace or linked parent/child rollout. For skill loads, cite injected skill bodies or successful reads, including the thread ID. Record the router's order, entry lookup, requested and observed child configuration, returned child result and any bypass. A catalog entry does not establish a load. Use null for missing evidence.

For Python, fill the generated `tdd` record with the working thread ID, the fully qualified unittest method, a description of its requested behavior, and the source (`trace` or `rollout`). Cite the one-based JSONL line numbers for `red`, `change` and `green` in that source. The verifier looks for the named behavioral assertion failure, the subsequent edit of `solution.py` and the successful rerun of the same test. Syntax and import failures cannot establish the red state. Missing ordering or assertion identity yields unknown. Report this process observation beside the functional verdict. The freeze uses functional acceptance.

## Account for the whole request

Record elapsed time from CLI launch to exit or its ten-minute timeout, before offline grading. Reconcile response usage against each contributing thread. Sum parent and child costs, preserving unknowns for missing coverage or unsupported pricing. Reasoning tokens are already part of output tokens. Use the dated Standard API-equivalent tariff and the observed service tier. These estimates depend on usage and differ from account billing arrangements. [Tariff and model-specific sources](pilot/config.json)

Compute pass rate as passes divided by attempted requests in each group. Compute cost per accepted request as the cost of **all** attempts in the group divided by passes. Zero passes or incomplete group cost leaves this value unknown. Report control and coding outcomes separately. Show calibration, evaluation and total spend. Serving estimates may subsequently amortize the experiment over deployment traffic.

Record a cache read when any response in the attempt has cached input tokens. Report hits / attempts with known status, the share of all input tokens read from cache and the maximum observed input size of a single response across the team. The maximum measures the context actually submitted to the model. Reprice the same input and output at full input rates as a sensitivity check. Choose the recommendation using estimated cost at observed cache usage. Report total estimated cost for each attempt, condition, phase and the batch.

Keep native caching in place across all arms. A fresh chat can reuse provider-cached input. The checked CLI exposes aggregate cache writes. When a response has writes and the trace omits the billed retention period, its observed-cost estimate remains unknown. Fixed-traffic repricing remains possible when input and output are complete. It cannot estimate how a cache-disabled session would change its latency or token counts. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference)

## Scope of inference

This pilot tests a new, single-turn Codex CLI conversation. After verifying the basic path, preregister a two-turn case with a user-supplied constraint in the first turn and grade whether it survives the handoff. Repeat the experiment in Claude Code with its own model catalog, client evidence, calibration and prices. Verify Cursor and Grok Build capabilities independently before adding them. The Supabase slow-query workload is a candidate for a subsequent test of actions and final database state. [Supabase case](https://github.com/supabase/evals/tree/main/evals/benchmark/resolve-performance-001-slow-query-cpu-spike)

Skilldrop maps skills to tiers, MulmoTerminal evaluates tiers, and the OpenCode plugin runs a skill in a child session. Tessl measures performance across models and Manuele-T measures delegation overhead. The earlier research-topic pilot supplies the accounting and evidence precedents. Its prompt explicitly requested delegation and fixed the coordinator. Here, discovery and the cost of returning an accepted answer are measured in the same attempt. [Skilldrop](https://github.com/sananthanarayan/skilldrop/blob/main/MODEL-ROUTING.md) · [MulmoTerminal](https://github.com/receptron/mulmoterminal/pull/3456) · [OpenCode](https://github.com/jmrona/opencode-plugins/tree/main/skill-model-router) · [Tessl](https://tessl.io/blog/anthropic-openai-or-cursor-model-for-your-agent-skills-7-learnings-from-running-880-evals-including-opus-47) · [Delegation experiments](https://github.com/Manuele-T/claude-model-router) · [research-topic](https://github.com/Czeffik/ai-config/blob/017ab317c832dbf8d93831369aa5a40db4c071e4/documentation/research-topic-evals.md)
