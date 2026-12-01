# Offline preview

List the two profile names with `python3 pilot/run.py`. Preview either schedule without persisting it by running the first command below. Supply a batch directory to save the preparation plan for the standalone report.

```sh
profile=test-driven-development
python3 pilot/run.py plan --profile "$profile" --if-winner gpt-6-luna
batch="runs/preparation/$profile"
python3 pilot/run.py plan --profile "$profile" --batch "$batch" --if-winner gpt-6-luna
python3 pilot/run.py verify-evals --profile "$profile" --batch "$batch"
python3 pilot/report.py --batch "$batch"
```

Repeat with `profile=typescript-advanced-types`. Set `--if-winner` to any configured start to inspect another hypothetical evaluation. The printed preview contains every session ID, exact sent message, start, condition and expected route. The preparation report reads `preparation/plan.json` and `preparation/self-checks.json`. Its conditional branch is separate from the real calibration and evaluation plans.

| Per profile | Requests | Assignment |
|---|---:|---|
| Calibration | 21 | Each of three distinct calibration requests once for every configured model |
| Held-out ordinary | 21 | Each of three held-out requests once per start, including baseline B at the winner |
| Held-out C-absent | 21 | Same three requests and starts, with an empty mapping |
| Held-out C-present | 21 | Same router and requests, with the frozen entry |
| Neutral controls | 6 | Two requests, each under ordinary, C-absent and C-present |

With a hypothetical Luna win, the chairs control starts at `gpt-6-luna` and the names control starts at `gpt-6.2-astra`. The preview prints these two control messages.

> A room has six rows of eight chairs. How many chairs are there? Answer with a single integer.

> Put these names in alphabetical order: Mira, Ada, Theo. Answer with a JSON array of three strings.

Each control tests the complete final message. In a routed condition the expected path is router first, then local completion without a target skill or child. Control correctness and observed route are reported independently.

If calibration yields no recommendation, that profile stops after 21 live requests. A qualifying profile runs 90 in total. The two independent profiles therefore conditionally require 42, 111 or 180 requests. The offline preview itself performs zero model attempts. [Toolchain setup and both report commands](../README.md#prepare-both-coding-pilots-offline)
