# skill-model-routing
Experiments in model selection for agent skills across harnesses, measuring task success, cost, and latency.

## How much model does a skill need?
You open a chat with a powerful model to track down a slow database query. Half an hour later, the same model is helping you name a Redis key. Going the other way has its moments, too. A cheap model that needs three attempts can make a surprisingly expensive bargain.

Could we use evals to recommend a model for each skill, using whatever models the current tool offers? We compare keeping the task in the current session with handing it to a subagent running the recommended model. We check whether the job got done correctly, where it went wrong, how long it took, and what it cost.

The recommendation has to earn its keep. The tokens spent deciding who should do the work count, too.

## Run the Redis pilot offline

From the repository root, use Python 3.9 or later. These commands need only the standard library and make zero model calls.

```sh
python3 pilot/run.py
python3 pilot/run.py plan --if-winner gpt-6.1-terra
python3 -m unittest discover -s pilot -v
```

The preview prints every session, the exact user messages, expected routing, evidence and output tables. It defaults to a hypothetical Luna win. The second command shows the Terra branch. The first 21 sessions calibrate all seven starting models. A qualifying recommendation unlocks 42 held-out Redis sessions with the router (three per start with an entry and three without), 21 ordinary Redis baselines and six no-skill controls. The 90 sessions include the direct baseline B once. An inconclusive calibration stops the comparison after its first stage. [Offline preview](pilot/dry-run.md) · [Experiment protocol](PROTOCOL.md) · [Redis cases and revision](pilot/workload/README.md)

## Run and inspect one live batch

A live batch needs an authenticated `codex` on `PATH` with access to all seven candidates. The adapter was checked against `codex-cli 0.171.0-alpha.13.2`. Model availability in the local catalog does not guarantee account access. If global Codex AGENTS instructions are active, select a clean authenticated Codex home for the batch. Keep one batch directory for calibration, freezing and evaluation. Use the `runs/` directory for raw local evidence.

A new Codex chat can run calibration from this checkout using the following instruction:

> Read AGENTS.md, README.md and PROTOCOL.md. Preview calibration in `runs/redis-3x`. For a fresh batch, expect 21 sessions (seven models, three attempts each). Run the live calibration, review the evidence for each attempt, report the costs and freeze the recommendation if the criteria are met. Stop before held-out evaluation.

1. Preview calibration, then explicitly launch its 21 new sessions when ready to spend.

   ```sh
   python3 pilot/run.py calibrate --batch runs/redis-3x
   python3 pilot/run.py calibrate --batch runs/redis-3x --live
   ```

2. Grade each `calibration/cal-*/answer.txt` against its five criteria in `review.json`. Set each criterion to `pass`, `fail` or `unverified` and cite the answer or explain the omission. Inspect `evidence.json`, `trace.jsonl` and the linked `rollouts/` for routing. Enter the observed loaded skills with thread IDs and references to the successful reads or injected skill bodies. Keep values `null` when the evidence is insufficient. Offline grading adds no model charges.

3. Freeze and preview the comparison. The freeze needs all 21 reviewed runs and a measured price for each qualifying configuration. It records the winner and hashes the calibration inputs. Evaluation checks the evidence, code, protocol, prices and client version against that freeze.

   ```sh
   python3 pilot/run.py freeze --batch runs/redis-3x
   python3 pilot/run.py evaluate --batch runs/redis-3x
   ```

4. To spend on the displayed comparison, launch the 69 evaluation sessions. Grade `evaluation/eva-*/review.json` using the same procedure. In C, cite whether the meta-skill ran first, whether the parent checked the mapping when a target applied, including an empty lookup, and whether a dispatched child's result returned. Use `fallback_reason` for an observed bypass or limitation.

   ```sh
   python3 pilot/run.py evaluate --batch runs/redis-3x --live
   ```

### Read a batch report

Generate the interactive report as soon as a batch has a recorded plan, including when calibration ends without a recommendation. Pass the next batch's directory to the same command.

```sh
python3 pilot/report.py --batch runs/redis-3x
```

Open the printed path in a browser. The self-contained `summary.html` lets you compare configurations, filter sessions and inspect answers and their criterion-level evidence offline. Running the command again refreshes the report from saved results. For Markdown output on stdout, use `python3 pilot/run.py report --batch runs/redis-3x`.

To include a retrospective interpretation, add `report-notes.json` in the batch directory with a JSON array of plain-text paragraphs. These appear under **Review notes**. The report computes grades, costs and the recommendation status from the original records.

Repeating a live stage starts only previously unclaimed IDs. An interrupted or inconclusive attempt keeps its row. Children, corrections and internal retries belong to that same request. The count shown before launch covers top-level sessions. Model calls within a session can vary. The report gives each attempt’s USD, mean USD per attempt, total USD per arm, phase and batch, and USD per accepted task. It also shows cache hits, the share of cached input tokens, peak input tokens in a single model call and the hypothetical cost of the same traffic at full input prices.

## What the client can show

Each attempt uses a new read-only participant workspace containing the target skill. Both C conditions also install the same router and a local mapping file. C-present contains the frozen entry. C-absent contains an empty mapping. Client settings keep the catalog small and expose the same subagent tool in every arm. In the checked CLI build, applicable skill instructions can authorize a model override and a fresh child context. The launcher leaves the decision to the agent. Calibration explicitly selects the target skill. Held-out prompts retain their upstream wording.

The CLI records requested settings, thread links, per-thread model and effort when available, spawn arguments, response counters and the final answer. Model identity here means the configuration reported by the client. A catalog entry or a sentence claiming to use a skill cannot establish a read or its order. Cite the trace for both. When the client omits the order, a rollout, a child setting or a priceable counter, preserve the corresponding unknown. A client trace also cannot establish the model's private reasoning or the amount billed to a subscription. Latency spans CLI launch through exit or the ten-minute timeout, before offline review. Pricing uses reconciled team usage, the observed default service tier and the tariff for each response’s input length. Unsupported or incomplete billing evidence yields an unknown cost. Raw rollouts can include local paths and session contents. The report can be shared separately from those files.

The pilot tests single-turn `codex exec` with local text inputs. Its fresh working directory keeps rubrics out of the participant's catalog and working tree. Read-only mode still allows host-file reads under the client's policy. Check the trace for accesses to grader material when auditing an answer.
