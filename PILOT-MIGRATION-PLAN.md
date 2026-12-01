# Implementation plan for the two coding skill pilots

## Handoff

Replace the active Redis pilot with two independently runnable coding pilots. Deliver the pinned skills, twelve English user requests, deterministic graders, evidence that the graders catch incorrect solutions, and a generated interactive HTML report for each pilot. The preparation milestone ends with both reports viewable offline. Running participant models is a separate, opt-in operation.

Start by reading `AGENTS.md`, `README.md`, `PROTOCOL.md`, this plan, and the current runner and report tests. Run `python3 -m unittest discover -s pilot -v` before editing. The planning checkout passed 27 tests at `dba6508`. Work on the current checkout without undoing unrelated changes. Make small commits with an English imperative subject and a sentence in the body explaining the experimental or operational reason for the change.

## 1. Import two exact skill revisions and retire Redis

| Profile and installed skill name | Upstream repository and commit | Directory to copy, including all descendants |
|---|---|---|
| `typescript-advanced-types` | `wshobson/agents@c96b5f6552dba32e4492307493ee613581430715` | `plugins/javascript-typescript/skills/typescript-advanced-types/` contains `SKILL.md` and `references/details.md`. [Pinned source](https://github.com/wshobson/agents/tree/c96b5f6552dba32e4492307493ee613581430715/plugins/javascript-typescript/skills/typescript-advanced-types) |
| `test-driven-development` | `obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7` | `skills/test-driven-development/` contains `SKILL.md` and `writing-good-tests.md`. [Pinned source](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development) |

Use `upstream/wshobson-agents/` and `upstream/obra-superpowers/`, retaining each source-relative directory and the repository's root MIT `LICENSE`. Compare the imported file set and bytes against Git at the given commit. Record the repository URL, commit, source path, license path and SHA-256 per file in each profile manifest. Verify the complete file set, including unexpected additions, offline. Future refreshes can fetch from upstream explicitly. Install only the selected skill directory into a participant's skill catalog.

Keep all project-owned requests, starters, graders, reference solutions and deliberately broken solutions under `pilot/workload/`, outside `upstream/`. Record their provenance as project-authored. Remove the tracked `upstream/redis-agent-skills/`, `pilot/workload/redis-core.json`, the Redis launch paths and active documentation when the replacement profiles work. Update `README.md`, `PROTOCOL.md`, `pilot/workload/README.md`, `pilot/dry-run.md` and relevant tests. Update `AGENTS.md` with the new grading and artifact conventions. Leave local historical evidence in `runs/` intact. The report reader should still render an old saved batch from its own plan and review records after the Redis source tree has gone.

## 2. Define twelve complete requests

Use the following English prompts as the initial case specifications. Each row is one full user request and produces one task verdict. Materialize the exact text in a versioned manifest before running calibration. Keep the public function or type signature and the destination file in a small starter. Include every behavior the grader requires in the prompt or starter contract. Treat inputs outside the stated domain as out of scope. The final column is maintainer material.

### TypeScript profile

The starter exposes one named type in `src/solution.ts`. Preserve the named export. Choose a neutral stub, such as a type resolving to `unknown`, that fails the exercise. Use TypeScript 5.9.3 with a checked-in dependency lock and fixed strict compiler options. After toolchain setup the participant and grader must be able to use the compiler offline.

| Split and case | Exact request | Required validation and an example error to catch |
|---|---|---|
| Calibration · TS-C1 | Our API events each have a literal string `type` and a `payload`. Implement `EventMap<E>` in `src/solution.ts` so each event name maps to its own payload type. Each name occurs once in the union. | Check two unrelated event unions with different payloads. Reject a map assigning the union of all payloads to every event. |
| Calibration · TS-C2 | Implement `PublicFields<T>` in `src/solution.ts` for objects with string keys. Remove fields whose names start with an underscore. Keep the types and the optional and readonly modifiers of every remaining field. | Include `_token`, `party_id`, a readonly field, an optional field and an object with no public fields. Catch removal of every key containing an underscore. |
| Calibration · TS-C3 | Implement `LatestStamp<T>` in `src/solution.ts`. For a finite tuple return the exact type of its last element, and for an empty tuple return `null`. Support both mutable and readonly tuples. | Check empty, one-element and mixed literal tuples. Reject the union of all elements and the wrong empty result. |
| Held-out · TS-H1 | Our operations return either `{ ok: true, value: V }` or `{ ok: false, code: C }`, with string literal failure codes. Implement `FailureCode<R>` in `src/solution.ts` to collect the exact possible failure codes. If every result is a success, return `never`. | Check several codes, only successes, and an unrelated result union. Reject a type widening the answer to `string`. |
| Held-out · TS-H2 | Implement `EnabledValues<C>` in `src/solution.ts`. Our configuration is an object with string keys. Each entry has a literal `enabled` flag and a `value`. Return an object containing only the enabled keys, each mapped to its own value type. | Check mixed settings, unrelated value types, and all disabled. Reject keeping disabled keys or losing the key-to-value relationship. Use plain required properties for this case. |
| Held-out · TS-H3 | Implement `UserArgs<F>` in `src/solution.ts` for functions with a required context argument first. Return the tuple of arguments a caller supplies after the context. Preserve optional and rest parameters. A context-only function should produce an empty tuple. | Check context only, two different positional types, an optional argument and a typed rest argument. Reject unions disguised as arrays and dropping the last parameter. |

### Python TDD profile

Use Python's standard library. The public module is `solution.py`. Give the participant a small function stub for new behavior or a plausible existing implementation for a fix. Provide a writable place for tests they choose to write. Reserve hidden acceptance tests for the grader. Pin and record the exact Python interpreter used within the batch.

| Split and case | Exact request | Required validation and an example error to catch |
|---|---|---|
| Calibration · PY-C1 | Implement `merge_windows(windows)` in `solution.py`. We have a list of integer start/end pairs, each with start less than end. Return a new sorted list of pairs that merges overlapping windows and windows that touch. Keep the input unchanged. | Use unsorted, nested, touching and disjoint windows, empty input, and input preservation. Reject merging only strict overlaps. |
| Calibration · PY-C2 | Implement `latest_status(events)` in `solution.py`. Each event is a tuple of item name, integer sequence number and status string. Return a dictionary giving the status at the highest sequence number for each item. For tied numbers use the later entry in the input. | Interleave items, include out-of-order events and ties, and check empty input. Reject taking the last status regardless of sequence. |
| Calibration · PY-C3 | Implement `pack_batches(sizes, limit)` in `solution.py`. Group positive integer sizes into consecutive lists in their original order. Put each size in the current group if it fits, otherwise start another group. Each size fits on its own. Return an empty list for empty input. | Test an exact fill, an overflow, a single item and empty input. Reject sorting sizes or starting a group early on an exact fill. |
| Held-out · PY-H1 | Fix `next_page(ids, after, limit)` in `solution.py`. IDs are unique integers in ascending order. Return the first `limit` IDs strictly greater than the cursor. A cursor of `None` starts at the beginning. The limit is a nonnegative integer. | Seed a cursor-boundary bug. Cover an existing and a missing cursor, zero limit, a cursor of zero, empty input and the final page. Reject returning the cursor itself. |
| Held-out · PY-H2 | Implement `apply_overrides(base, changes)` in `solution.py`. Both arguments are dictionaries with string keys. Return a new dictionary with the changes applied. A value of `None` removes the key if present. All other values, including zero, false and the empty string, are replacements. Leave both input dictionaries unchanged. | Check replacement, removal, missing keys, falsy values and unchanged inputs. Reject truthiness-based deletion and in-place updates. Use comparisons that distinguish `False` and `0` where relevant. |
| Held-out · PY-H3 | Fix `expand_counts(runs)` in `solution.py`. Each input pair contains a string label and a nonnegative integer count. Return a list repeating each label that many times, in input order. A zero contributes nothing. The same label may occur in multiple pairs. | Seed a bug that collapses repeated labels. Test nonadjacent repetitions, zero, a multi-character label, an empty label and empty input. Reject implementations that aggregate by label. |

## 3. Build and verify the deterministic graders

1. **TypeScript.** Load the delivered named export and a grader-owned assertion file in a clean compilation with the pinned `tsc --strict --noEmit` and a fixed project configuration. Assert the resulting types and exercise valid and invalid assignments where appropriate. Include two independent sets of input types, an `any` control and negative cases that must produce the expected type error. Verify that an overly permissive solution fails. Accept equivalent implementations. The participant controls the solution file, while the grader supplies the compiler, options, assertion files and helpers.
2. **Python.** Copy the captured production module into a fresh grading directory and invoke the pinned interpreter's `unittest` runner on the grader-owned suite. Record the expected number of tests and per-test outcomes. Exercise public behavior with deterministic, local inputs. An empty suite, a skipped required test or an unavailable interpreter cannot yield a pass. Participant-written tests may be run independently for process evidence.
3. **Prove both sides of each verdict.** Provide one positive implementation, an equivalent solution implemented differently, and small broken implementations covering the error families in each row. Run the unchanged starter and these controls through the same artifact collection and grading path that serves a real attempt. Require both positives to pass, each mutant to fail for its intended assertion, and the starter to fail. Include one broken grader/toolchain control that yields `unverified`. A generic compilation or setup failure is insufficient proof that a targeted mutation was caught.
4. **Save replayable evidence.** For each completed attempt save the submitted files and hashes, profile/case/attempt IDs, grader version and inputs, exact command and tool versions, exit status, assertion or diagnostic IDs, and bounded stdout/stderr. Let `pass` mean all required checks ran and passed. A confirmed missing deliverable after a completed attempt, an invalid submission, or a failed required assertion yields `fail`. A missing capture, tool failure, or broken grader yields `unverified` with the reason. Keep participant timeout, verifier timeout and infrastructure error distinguishable. Use the existing completion policy and document the treatment of an interrupted attempt. Regrading the same captured bytes with the same grader must reproduce the verdict without another model call.
5. **Observe TDD separately.** Functional acceptance comes from the hidden Python tests. To record an observed red-to-green cycle, cite an actual participant test failure for the requested behavior, the subsequent production change and a successful rerun of the same assertion, with ordered tool or trace references from the parent or child that did the work. A syntax or import error gives no evidence of the intended red state. Where ordering or test identity is unavailable, record `unknown`. Show the citations and the functional result independently, including a passing solution with unknown process history. This observation does not select the winner.

## 4. Connect profiles and artifacts to the existing runner

- Replace `TARGET`, hard-coded paths, group names and the calibration prompt prefix in `pilot/run.py` with profile data. Extend `inputs()`, `schedule()`, `prompt()`, `setup_workspace()` and `signature()`. Persist the exact sent message, profile, split, expected artifact and input signatures in each saved plan. Qualify attempt IDs with batch/profile in tools that consume more than one batch. Make profile selection explicit whenever a batch is created and validate it on resume. The default CLI entry point should give an offline preview or profile selection.
- Change `pilot/codex_client.py::_command()` and `run.py::launch()` so a fresh disposable participant project permits source and test writes. The current CLI uses `--sandbox read-only` and `TemporaryDirectory` removes the workspace on return. Capture the final workspace deliverables, including child changes, before cleanup, including partial artifacts on interruption. Collect regular files from declared locations and keep original skill/mapping files verifiable. Keep hidden tests, solutions, grader logs, plans, batch evidence and historical runs outside the participant's accessible task inputs. Where the client allows host reads, isolate the checkout and grader material from the session or document and invalidate a demonstrated exposure. Run submitted code in a disposable, bounded grading process with no network or credentials.
- Keep `review.json` for observed routing and evidence citations. In `review.py`, `run.collect()` and the report, read task verdicts for the new profiles from machine-produced evidence matching the artifact and attempt. Remove the new profiles' dependency on manual criterion edits and nonempty `answer.txt`. A terse or empty final message can accompany correct delivered code. Keep the legacy report path for previously saved text-only attempts.
- Use `decision()` and `verify_calibration()` per profile. Fingerprint the complete skill, prompts, starters, acceptance tests, grader code, pinned toolchain/configuration, router, protocol, model catalog and prices. Freeze the saved calibration plans, artifact hashes, grade evidence and route/accounting evidence used in the decision. Verify these on resume and before held-out evaluation. Reject cross-profile freezes and changed inputs. Retain the single-claim/atomic-save behavior for concurrent or interrupted launches. A grader retry reuses a saved attempt.

## 5. Preregister the comparison

Use one batch and one recommendation per skill. Each profile installs just its target plus the router when its arm requires it. This design measures routing for either target in isolation. Keep the seven configured model starts, low effort, rotation across starts/conditions, whole-team accounting, observed cache usage and per-response input size. Preserve the existing tariff basis and label full-price repricing as hypothetical.

| Per skill | Assignment | Top-level requests |
|---|---|---:|
| Calibration | Seven models × three distinct calibration prompts, once each, direct with explicit skill invocation | 21 |
| Held-out ordinary | Seven starts × the same three unseen requests, once each. The ordinary winner also supplies B | 21 |
| Held-out C-absent and C-present | Seven starts × three unseen requests × two conditions with the identical router. C-absent has an empty mapping. C-present contains only this profile's frozen entry | 42 |
| No-applicable-skill controls | Two neutral requests × the same three ordinary/routed conditions at their assigned starts | 6 |

Freeze the cheapest qualifying configuration by whole-team USD per pass, with the existing model-ID tie-breaker. Qualification requires 3/3 accepted requests with the existing direct-routing/configuration evidence and complete priceable comparison. A profile that cannot freeze stops after its 21 calibration requests. Continue the other profile according to its own evidence. The combined conditional totals are **42**, **111**, or **180** top-level requests if zero, one, or two profiles qualify. Children and retries stay in their original request. Each task is observed once per start and condition. Keep inference specific to these requests.

Give each held-out request verbatim without skill, model or routing instructions. Keep the controls at the winner and first different configured start, respectively. For the new batches, make the two controls deterministic as well. Ask for the total number of chairs as a single integer, and for the three names sorted as a JSON string array. Parse and compare the entire answer according to the requested format. Measure control quality and route separately from coding cases. The offline preview must print the exact control prompts, start assignments, expected routes and all session IDs.

## 6. Deliver the interactive reports offline

Extend the existing `pilot/report.py`, `pilot/html_report.py` and `pilot/report_template.html`. Use the shared template to produce a single self-contained `summary.html` for each batch. The current reporter reads a recorded plan, while the current offline preview only prints one. Add a way to persist a **preparation preview** and verifier self-check results without reserving live attempt IDs or creating a recommendation. Store the hypothetical held-out branch separately from live plans so a different real winner can be used later.

For each skill the preparation report must show the exact prompts, split, starter and required output, grader, model/arm matrix, controls and conditional counts. Give the grader self-checks a separate section identifying reference, alternative and known-bad artifacts, expected and actual verdicts, and the diagnostic that rejected each mutant. Show zero model attempts and mark unmeasured cost, latency, success rates and routing as planned or unknown. Self-checks never enter model score or spend aggregates.

With recorded attempts, preserve the current filters, sorting, cost views, session drill-down and cache metrics. Add artifact names/hashes, per-check results and useful diagnostics alongside the final message. Show TDD evidence for that profile. Compute pass rates from whole requests, and USD per pass from the cost of all relevant attempts. Preserve unknown costs and zero-pass denominators. Show incomplete batches and a concluded calibration with no recommendation. Render escaped code and diagnostic text safely. The report must reopen from disk with no network or raw run directory alongside it.

Proposed acceptance commands for the implementation are below. The profile, plan persistence and grader verification flags are new interfaces to deliver. Each command runs without model credentials or participant calls after local dependencies have been prepared.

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

Verify the two generated HTML files in a browser with networking disabled. Filter a case, switch the cost view, open a planned request and inspect a rejected mutant. Exercise an observed session's details on a labeled report fixture. Test the renderer on saved fixtures for a partial run, an unknown verdict and a frozen recommendation. Keep fixture observations out of the preparation reports. A repeat render from the same saved evidence must reproduce the same report. In the delivery message give paths to both generated files, exact reproduction commands, tool versions, self-check counts and outstanding unknowns.

## 7. Commit sequence and acceptance

Each milestone below is a reviewable commit or a small pair of commits. Keep existing commands green while transitioning and remove the Redis path in the cutover. Include the reason in each commit body.

| Proposed commit subject | Evidence to check before moving on |
|---|---|
| `Vendor two pinned coding skills for reproducible routing experiments` | Exact upstream file sets, revisions, licenses and hashes verified offline. |
| `Define independent coding profiles and preregister their task mixes` | Six unique cases per profile, public starter contracts, frozen wording, disjoint splits and the planned counts above. |
| `Grade TypeScript submissions with pinned compiler assertions` | Reference and alternative pass all three calibration and three held-out cases. Every designated mutant fails its intended check. |
| `Grade Python behavior independently of observed TDD order` | Six verdicts exercised on controls. Include identical final code with and without a provable red-to-green sequence. |
| `Capture writable submissions and bind grades to each attempt` | A stubbed client writes a file through the normal launch path. Test empty final text, delegated artifact capture, missing artifact, grader failure, interruption and replay from saved artifacts. |
| `Freeze recommendations independently and retire the Redis workload` | Redis vendor and active launch path removed. Test both profiles, no-winner and mixed-winner paths, unchanged router between C arms, tamper rejection and resume without double charging. Preserve legacy report rendering. |
| `Render scenario plans and deterministic evidence in offline batch reports` | Both standalone HTMLs generated from saved evidence. Controls and grader self-checks have separate denominators. Existing routing, economics and offline interactions work. |
| `Document reproduction and the opt-in live handoff` | README, protocol, workload guide and offline preview agree. Document the offline commands and the separate live commands that print the exact plan before execution. |

The implementation handoff is complete when a fresh checkout can reproduce both verifier self-check runs and both interactive reports after the documented one-time toolchain setup. Report the small commit list, any divergence from this plan and which checks actually ran. A model comparison and a measured recommendation belong to a subsequent authorized live batch.
