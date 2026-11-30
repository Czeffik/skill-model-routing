---
name: check-model-recommendations
description: Before carrying out a user request that may fit an installed task skill, check whether a measured model recommendation applies. Select the execution model for that skill in Codex CLI.
---

# Check model recommendations

Identify the applicable target skill from the user's request, earlier context and the installed skill descriptions. An explicit model choice from the user takes precedence. If the user chose a model or no task skill fits, follow the ordinary execution path.

For a matching skill, read `references/recommendations.json` relative to this file. The pilot installer supplies measured entries for the installed revisions. Look up the exact target skill name under `recommendations` when `tool` matches the current client. Each entry names its eval `profile`, skill `revision`, `model` and `reasoning_effort`. Use the ordinary path if the file, match or required configuration is missing.

Compare both recommended settings with the session configuration. Prefer settings exposed by the client. The file's `current` object records the configuration requested at launch and can supply a missing setting. If both settings match, load and execute the target skill here.

For a difference, use the client's subagent tool if this session permits delegation and the tool accepts both settings. Set the exact recommended model and reasoning effort. Use a fresh child context when the client requires it for overrides. Give the child the installed target skill path, the user's task and inputs, relevant facts and constraints from earlier turns, and the expected deliverable. Ask it to execute that skill directly and return the result to you. Wait for the result, check it against the request, and answer in the original conversation.

If the configuration is indeterminate, the requested handoff is unavailable, or the child fails, continue in the current session using the ordinary execution path.

For each decision, record the path taken and its reason in a brief progress message. Describe model settings as requested unless the client confirms them.
