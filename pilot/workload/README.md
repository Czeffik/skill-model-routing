# Redis workload

The [manifest](redis-core.json) pins the Redis MIT license, the complete `redis-core` skill and its evaluation cases. Copy only the skill directory into the agent's skill catalog. The evaluator supplies each upstream prompt verbatim and keeps the expectations outside the session. These are text advice tasks. They require no database or input files. [Upstream source at the pinned revision](https://github.com/redis/agent-skills/tree/74708dab4b3f81a9845803c3f642a4f7d443af69)

| Split | ID | Upstream case | What it exercises |
|---|---:|---|---|
| Calibration | 1 | object-profile-cache | Select a structure for independent field updates and name its key |
| Calibration | 2 | unique-membership | Select a structure for unique members and show how to count them |
| Held-out | 3 | leaderboard-ranking | Select a structure for ranks and name its key |
| Held-out | 4 | key-naming-cleanup | Replace five keys and explain the naming convention |

This split follows upstream case order and keeps whole prompts together. Every case tests key naming. Cases 1–3 also test structure selection. The skill itself contains several of the expected examples. Two held-out prompts can expose activation failures, handoff overhead and run-to-run variation for these requests. Additional repetitions sample the same two prompts. A broader reliability claim needs new independent cases.

The upstream matrix uses two repetitions, three Anthropic models and a Claude judge. Its published with-skill scores range from 98% to 100%. The unit there is a graded expectation. For this pilot, acceptance requires meeting every expectation for one answer. A local Codex recommendation requires calibration in Codex. [Upstream matrix](https://github.com/redis/agent-skills/blob/74708dab4b3f81a9845803c3f642a4f7d443af69/evals/redis-core/core/model-matrix.json) · [Published benchmark](https://github.com/redis/agent-skills/blob/74708dab4b3f81a9845803c3f642a4f7d443af69/evals/redis-core/core/baselines/aggregate-benchmark.md)
