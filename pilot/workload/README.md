# Redis workload

The [manifest](redis-core.json) pins the Redis MIT license, the complete `redis-core` skill and its evaluation cases. Copy only the skill directory into the agent's skill catalog. The evaluator supplies each upstream prompt verbatim and keeps the expectations outside the session. These are text advice tasks. They require no database or input files. [Upstream source at the pinned revision](https://github.com/redis/agent-skills/tree/74708dab4b3f81a9845803c3f642a4f7d443af69)

| Split | ID | Upstream case | What it exercises |
|---|---:|---|---|
| Calibration | 1 | object-profile-cache | Select a structure for independent field updates and name its key |
| Calibration | 2 | unique-membership | Select a structure for unique members and show how to count them |
| Held-out | 3 | leaderboard-ranking | Select a structure for ranks and name its key |
| Held-out | 4 | key-naming-cleanup | Replace five keys and explain the naming convention |

This split follows upstream case order and keeps whole prompts together. Every case tests key naming. Cases 1–3 also test structure selection. The skill itself contains several of the expected examples. Two held-out prompts can expose activation failures, handoff overhead and run-to-run variation for these requests. Additional repetitions sample the same two prompts. A broader reliability claim needs new independent cases.

### Prompt and rubric alignment

The profile-cache prompt asks how to store a flat object whose fields change independently. Its expected output calls for a Hash, an explanation of field updates and a key example. Criterion 3 covers the user's proposed serialized JSON string. Criterion 5 concerns Redis JSON as an alternative for nested data. It leaves room for two readings: requiring every answer to mention the nested-data case, or checking its justification only when an answer proposes Redis JSON. To measure how well the answer addresses the user's request, the latter reading allows omission and requires a nested or hierarchical use case when recommending that alternative. Record the chosen reading in the versioned grading protocol before a future comparison. [Original prompt, expected output and criteria](../../upstream/redis-agent-skills/evals/redis-core/core/evals.json)

The leaderboard prompt asks for score updates, the top ten and a player's rank. Its operations criterion accepts an example from any one of these categories. A five-criterion pass can therefore leave some requested operations unexplained. The likes and key-cleanup cases directly cover their requested operations and replacements. [Held-out cases](../../upstream/redis-agent-skills/evals/redis-core/core/evals.json)

The upstream matrix uses two repetitions, three Anthropic models and a Claude judge. Its published with-skill scores range from 98% to 100%. The unit there is a graded expectation. For this pilot, acceptance requires meeting every expectation for one answer. A local Codex recommendation requires calibration in Codex. [Upstream matrix](https://github.com/redis/agent-skills/blob/74708dab4b3f81a9845803c3f642a4f7d443af69/evals/redis-core/core/model-matrix.json) · [Published benchmark](https://github.com/redis/agent-skills/blob/74708dab4b3f81a9845803c3f642a4f7d443af69/evals/redis-core/core/baselines/aggregate-benchmark.md)
