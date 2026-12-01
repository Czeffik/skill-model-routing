# skill-model-routing
Experiments in model selection for agent skills across harnesses, measuring task success, cost, and latency.

## How much model does a skill need?
You open a chat with a powerful model to track down a slow database query. Half an hour later, the same model is fixing an off-by-one error in a pagination helper. Going the other way has its moments, too. A cheap model that needs three attempts can make a surprisingly expensive bargain.

Could we use evals to recommend a model for each skill, using whatever models the current tool offers? We compare keeping the task in the current session with handing it to a subagent running the recommended model. We check whether the job got done correctly, where it went wrong, how long it took, and what it cost.

The recommendation has to earn its keep. The tokens spent deciding who should do the work count, too.

## Python pilot results · 1 December 2026

Adding the `gpt-6-luna` recommendation increased the estimated cost per accepted coding request by **44.8%** in this batch. The same router ran with and without the entry. Each of seven starting models received the same three held-out requests once per condition.

| Held-out coding condition | Accepted | Team cost (USD) | USD per accepted request |
|---|---:|---:|---:|
| Ordinary session | 21/21 | 1.8904 | 0.0900 |
| Router with an empty map | 20/21 | 1.6488 | 0.0824 |
| Router with the Luna entry | 20/21 | 2.3867 | 0.1193 |

At the six starts other than Luna, both routed conditions passed 18/18. The entry raised estimated cost per pass from $0.0911 to $0.1322. The parent delegated to Luna in 12 of those 18 sessions. Both coding failures occurred when Luna itself started the repeated-label task with the router installed. All six neutral controls returned the requested answer.

Total estimated spend at observed cache usage was $2.5962 for calibration and $6.2362 for evaluation including controls. The interactive report contains the 90 session records, acceptance checks, routing evidence and costs. Download the HTML and open it locally to use the filters. [Interactive report](results/2026-12-01-python/summary.html) · [Frozen recommendation](results/2026-12-01-python/recommendation.json)

## Prepare both coding pilots offline

The TypeScript profile grades a delivered type against compiler assertions. The Python profile grades a delivered function against hidden acceptance tests and records observed TDD separately. Both have three calibration requests and three distinct held-out requests. One batch covers one profile. [Workload and provenance](pilot/workload/README.md) · [Experiment protocol](PROTOCOL.md)

From the repository root, use Python 3.9 or later, Node.js and npm. The Python grader uses the standard library. The verifier sandbox uses macOS Seatbelt (`sandbox-exec`) or Linux bubblewrap (`bwrap` with working user namespaces). Prepare the locked TypeScript 5.9.3 compiler once using the npm registry or a populated npm cache.

```sh
npm ci --prefix pilot/workload/typescript-advanced-types/toolchain --ignore-scripts --no-audit --no-fund
```

With those tools installed, the following commands run without network access, model credentials or participant calls.

```sh
python3 -m unittest discover -s pilot -v
for profile in typescript-advanced-types test-driven-development
do
  batch="runs/preparation/$profile"
  python3 pilot/run.py plan --profile "$profile" --batch "$batch" --if-winner gpt-6-luna
  python3 pilot/run.py verify-evals --profile "$profile" --batch "$batch"
  python3 pilot/report.py --batch "$batch"
done
```

Open each generated `summary.html` directly from disk. Filter by case or starting model, switch the cost view, open a planned request, or inspect a mutant's failed check. The preparation reports show the exact prompts and starter contracts, conditional assignments and local verifier results. A preparation branch has zero participant attempts. Its assumed winner does not create a recommendation or reserve a live attempt. [Preview details](pilot/dry-run.md)

## Run a live batch

An opt-in live stage needs an authenticated `codex` on PATH and account access to all seven configured starts. If global Codex AGENTS instructions are present, use a clean authenticated Codex home. Use a fresh batch for a new profile or experimental revision. The following example runs the Python profile. Set `profile=typescript-advanced-types` and use a separate directory for the other pilot.

```sh
profile=test-driven-development
batch="runs/live/$profile"
python3 pilot/run.py calibrate --profile "$profile" --batch "$batch"
```

Review the printed messages, session IDs, starts and expected routes. The separate live invocation prints the exact pending plan before submitting the 21 calibration requests.

```sh
python3 pilot/run.py calibrate --profile "$profile" --batch "$batch" --live
```

Each request has a new writable participant project. Its declared solution and test files are captured before cleanup. The machine grader supplies the functional verdict. Review the parent and child routing evidence in each attempt's `review.json`, citing actual loads and configuration. Cite any demonstrated exposure to hidden grader material in `grader_exposure`. For Python, record trace-backed TDD order where available. Keep unknown observations empty. If a verifier needs to run again, replay the captured bytes before freezing.

```sh
python3 pilot/run.py regrade --profile "$profile" --batch "$batch" --attempt cal-01
python3 pilot/run.py freeze --profile "$profile" --batch "$batch"
```

A freeze requires 3/3 accepted requests for at least one model, verified direct use and a priceable ranking. Each profile makes this decision independently. A completed calibration with no qualifying model ends that batch. Generate its report directly. With a frozen winner, preview the 69 evaluation requests. Run the separate live command only when ready to spend on that plan.

```sh
python3 pilot/run.py evaluate --profile "$profile" --batch "$batch"
python3 pilot/run.py evaluate --profile "$profile" --batch "$batch" --live
python3 pilot/report.py --batch "$batch"
```

Repeated live invocations claim only unstarted IDs. A failure or interruption keeps its original row and any available evidence. A grader retry stays within the saved attempt. Keep the capture, submission, review and accounting records together under the same batch directory.

## Read and share a report

The HTML reporter reads saved evidence, including partial live batches, independently of the participant toolchain. Rerun it after grading or reviewing. The resulting single file includes the session explorer, commands and diagnostics, per-check results, routing evidence and costs. Markdown is also available on stdout.

```sh
python3 pilot/report.py --batch "$batch"
python3 pilot/run.py report --batch "$batch"
```

Costs include parent and child usage at observed cache rates and per-response input size. Unknown values propagate through totals. The full-input-price view gives a hypothetical cost for the same traffic. The model score counts whole coding requests. Neutral controls and verifier self-checks have separate denominators. Historical text-only batches render from their own plans, answers and cited reviews. Optional plain-text paragraphs in a batch's `report-notes.json` array appear under **Review notes**. Raw traces and rollouts can contain local paths and session contents.
