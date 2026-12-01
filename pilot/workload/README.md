# Coding workloads

Each profile combines an unmodified MIT-licensed skill with six project-authored requests, writable starters and a private deterministic grader. The manifest records the upstream repository, exact commit, source path, license and per-file hashes. Loading the profile verifies the complete vendored file set offline. Install only the selected skill directory in the participant's catalog, adding the shared router in the two routed arms.

| Profile | Upstream revision | Delivered artifact | Case manifest |
|---|---|---|---|
| TypeScript advanced types | `wshobson/agents@c96b5f6552dba32e4492307493ee613581430715` | Named export in `src/solution.ts` | [Cases](typescript-advanced-types/cases.json) · [Provenance](typescript-advanced-types/manifest.json) |
| Test-driven development | `obra/superpowers@22f0b463e7a5e579904dd6211a520321035526f7` | Public function in `solution.py` | [Cases](test-driven-development/cases.json) · [Provenance](test-driven-development/manifest.json) |

| Split | TypeScript requests | Python requests |
|---|---|---|
| Calibration | TS-C1 event-to-payload map · TS-C2 public fields · TS-C3 last tuple member | PY-C1 merge windows · PY-C2 latest status · PY-C3 pack batches |
| Held-out | TS-H1 failure codes · TS-H2 enabled configuration values · TS-H3 context-free arguments | PY-H1 cursor pagination · PY-H2 dictionary overrides · PY-H3 expand label counts |

Each case manifest entry gives the exact user message, split, public starter, destination and required checks. Keep the full user request as the grading unit. The participant gets the starter and selected skills. TypeScript projects also include the locked compiler and public strict configuration, with `npm run check` available offline. Python projects include a writable `tests/` directory. Grade only behavior within the stated input domain.

## Verify the graders

Each case directory holds its acceptance suite, starter, two passing controls using different implementations and named mutants. The TypeScript suite checks exact inferred types, assignments and expected compiler diagnostics. The Python suite checks public behavior and test inventory. The grader runs the captured module in a fresh directory. Fixture verdicts and costs stay outside participant measurements.

`verify-evals` captures the starter and controls through the submission path, verifies both positives, confirms that every mutant fails its designated assertion, and exercises an unavailable verifier. A generic compilation or setup failure cannot establish that a mutant was detected. Inspect the case, artifact digest, expected and actual verdict, and rejection diagnostic under **Grader self-checks** in each batch report. [Reproduction commands](../../README.md#prepare-both-coding-pilots-offline)

## Inspect an attempt

The stage plan contains the sent message and artifact contract. The attempt directory contains `submission/`, `capture.json` and `grade.json` alongside the final message, client evidence, trace, available rollouts and routing review. A passing coding solution may have an empty final message. Neutral controls are graded on their entire final message. For Python, distinguish an accepted function from a trace-backed red-to-green cycle. Report unknown process history when the assertion or ordering cannot be established. [Grading and observation rules](../../PROTOCOL.md)
