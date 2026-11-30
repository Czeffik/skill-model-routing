"""Run one opt-in Codex request and preserve client evidence for independent review."""

import json
import os
import shutil
import sqlite3
import subprocess
import time
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


# Codex CLI 0.171.0-alpha.13.2. A fresh SQLite directory belongs to just this request.
TREE = """
WITH RECURSIVE team(id) AS (
    SELECT ? UNION SELECT child_thread_id FROM thread_spawn_edges JOIN team
    ON parent_thread_id = team.id
)
SELECT t.id AS thread_id, e.parent_thread_id, COALESCE(t.agent_path, 'root') AS role,
       t.model, t.reasoning_effort AS effort, t.model_provider AS provider, t.rollout_path
FROM team LEFT JOIN threads t ON t.id = team.id
LEFT JOIN thread_spawn_edges e ON e.child_thread_id = team.id
ORDER BY t.created_at_ms, t.id
"""
TOKEN_FIELDS = ("uncached_input", "cached_input", "output")
REQUIRED_COUNTS = {"input_tokens", "cached_input_tokens", "output_tokens"}


def _command(directory, workspace, model, effort, codex_home):
    # The current login stays in place. Disable discovered personal/admin skills by path
    # so a personal skill with the same name cannot disable the project copy.
    disabled = set()
    for root in (codex_home / "skills", Path.home() / ".agents/skills", Path("/etc/codex/skills")):
        visited = set()
        for path, subdirs, files in os.walk(root, followlinks=True):
            folder = Path(path).resolve()
            if folder in visited:
                subdirs.clear()
                continue
            visited.add(folder)
            if "SKILL.md" in files:
                disabled.add(str(folder / "SKILL.md"))
    settings = [
        "skills.bundled.enabled=false", "project_doc_max_bytes=0", 'web_search="disabled"',
        'shell_environment_policy.inherit="core"', 'shell_environment_policy.ignore_default_excludes=false',
        'model_provider="openai"', 'service_tier="default"',
        "model_reasoning_effort=" + json.dumps(effort),
        "sqlite_home=" + json.dumps(str(directory / "state")),
        # Trust only the newly prepared working directory for this invocation.
        "projects={" + json.dumps(str(workspace)) + '={trust_level="trusted"}}',
    ]
    if disabled:
        entries = ["{path=" + json.dumps(path) + ",enabled=false}" for path in sorted(disabled)]
        settings.append("skills.config=[" + ",".join(entries) + "]")
    cmd = ["codex", "--no-daemon", "--ask-for-approval", "never", "exec", "--ignore-user-config",
           "--ignore-rules", "--skip-git-repo-check", "--sandbox", "read-only", "--json",
           "--disable", "apps", "--disable", "plugins", "--disable", "hooks", "--disable", "memories",
           "--enable", "multi_agent_v2", "--model", model, "--cd", str(workspace),
           "--output-last-message", str(directory / "answer.txt")]
    for setting in settings:
        cmd.extend(["-c", setting])
    return cmd + ["-"]


def _jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _turn_configuration(events, own_turns, database):
    """Only certify a single configuration if all billed turns and the thread row agree."""
    contexts = [e["payload"] for e in events if e["type"] == "turn_context"
                and e["payload"]["turn_id"] in own_turns]
    covered = {context["turn_id"] for context in contexts}
    return {key: value if contexts and covered == own_turns and all(c.get(key) == value for c in contexts) else None
            for key, value in database.items()}


def _usage(events, thread, root_id, seen_ids):
    """Use only this thread's records. Fork rollouts can repeat ancestor history."""
    totals = Counter()
    contexts = {}
    final = None
    standard_price = True
    own_responses = {}
    for event in events:
        data = event["payload"]
        if event["type"] == "turn_context":
            contexts[data["turn_id"]] = data.get("model")
        if event["type"] != "token_usage_record" or data["thread_id"] != thread["thread_id"]:
            continue
        rid = data["response_id"]
        if not rid or not thread["model"] or data["session_id"] != root_id or contexts.get(data["turn_id"]) != thread["model"]:
            raise ValueError("Usage lacks a verified session and model")
        if rid in own_responses and own_responses[rid] == data:
            continue
        if rid in seen_ids:
            raise ValueError("Conflicting response ID in team rollouts")
        seen_ids.add(rid)
        own_responses[rid] = data
        use = dict(data["usage"])
        if not REQUIRED_COUNTS.issubset(use):
            raise ValueError("Missing input, cached-input or output count in response usage")
        if use.get("cache_write_input_tokens") is None:
            use.pop("cache_write_input_tokens", None)
        if any(type(n) is not int or n < 0 for n in use.values()):
            raise ValueError("Invalid token count")
        if use["cached_input_tokens"] > use["input_tokens"]:
            raise ValueError("Cached input exceeds total input")
        if use.get("reasoning_output_tokens", 0) > use["output_tokens"]:
            raise ValueError("Reasoning tokens exceed total output")
        if "total_tokens" in use and use["total_tokens"] != use["input_tokens"] + use["output_tokens"]:
            raise ValueError("Response total differs from input plus output")
        # Both pilot models use a different tariff above 272K input per response.
        standard_price = standard_price and use["input_tokens"] <= 272_000 and use.get("cache_write_input_tokens") == 0
        totals.update(use)
        final = data["thread_token_usage"]
    if final is None:
        raise ValueError("Missing per-thread usage")
    # Older formats can omit cache-write counts while still exposing input/output.
    final = dict(final)
    if "cache_write_input_tokens" not in totals:
        final.pop("cache_write_input_tokens", None)
    if dict(totals) != final:
        raise ValueError("Per-response counts do not reconcile with the thread total")
    # A coordinator can finish while a child is still running. Require a completed
    # last task in every rollout before claiming a complete billable team total.
    lifecycle = [e["payload"].get("type") for e in events if e["type"] == "event_msg" and
                 e["payload"].get("type") in ("task_started", "task_complete", "turn_aborted")]
    if not lifecycle or lifecycle[-1] != "task_complete":
        raise ValueError("Thread did not record a completed final task")
    return totals, len(own_responses), standard_price


def _spawns(events, thread_id, own_turns, child_roles):
    requests = {}
    turn = None
    for line, event in enumerate(events, 1):
        data = event["payload"]
        if event["type"] == "turn_context":
            turn = data["turn_id"]
        if event["type"] != "response_item" or turn not in own_turns:
            continue
        if data.get("type") == "function_call" and data.get("name") == "spawn_agent":
            args = json.loads(data["arguments"])
            requests[data["call_id"]] = dict(thread_id=thread_id, line=line, task_name=args.get("task_name"),
                                              requested_model=args.get("model"),
                                              requested_effort=args.get("reasoning_effort"), verified=False)
        if data.get("type") == "function_call_output" and data.get("call_id") in requests:
            try:
                receipt = json.loads(data["output"])
            except (TypeError, ValueError):
                continue
            requests[data["call_id"]]["verified"] = isinstance(receipt, dict) and receipt.get("task_name") in child_roles
    return list(requests.values())


def _price(tokens, rates):
    values = {k: Decimal(str(rates[k])) for k in TOKEN_FIELDS}
    if any(not v.is_finite() or v < 0 for v in values.values()):
        raise ValueError("Invalid price on rate card")
    return sum(tokens[k] * values[k] for k in TOKEN_FIELDS) / Decimal(1_000_000)


def collect(directory, database, result, prices):
    """Collect once into a fresh result. A partial team never becomes a priced attempt."""
    result.update(root_id=None, delegated=None, threads=[], spawn_requests=[], tokens=None,
                  cost_usd=None, accounting_error=None, price_basis=prices.get("basis"), rates=prices.get("rates"))
    try:
        trace = _jsonl(directory / "trace.jsonl")
        roots = [e["thread_id"] for e in trace if e["type"] == "thread.started"]
        if len(roots) != 1:
            raise ValueError("Expected one started root in the CLI trace")
        root = result["root_id"] = roots[0]
        with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(TREE, (root,)).fetchall()
        known = {row["thread_id"] for row in rows}
        all_usage = {}
        seen = set()
        priceable = True
        if known - {None, root}:
            result["delegated"] = True
        # Preserve evidence and model settings even when a sibling's usage is missing.
        rollouts = directory / "rollouts"
        rollouts.mkdir(exist_ok=True)
        for row in rows:
            thread = dict(row)
            thread["database_configuration"] = {key: thread[key] for key in ("model", "effort")}
            thread.update(model=None, effort=None)
            source = thread.pop("rollout_path")
            thread["rollout"] = None
            result["threads"].append(thread)
            if source and Path(source).is_file():
                path = rollouts / (thread["thread_id"] + ".jsonl")
                shutil.copyfile(source, path)
                thread["rollout"] = str(path.relative_to(directory))
        for thread in result["threads"]:
            if not thread["rollout"]:
                raise ValueError("Missing linked thread rollout")
            events = _jsonl(directory / thread["rollout"])
            settings = [e["payload"]["thread_settings"] for e in events if e["type"] == "event_msg"
                        and e["payload"].get("type") == "thread_settings_applied"
                        and e["payload"].get("thread_id") == thread["thread_id"]]
            tiers = [item.get("service_tier") for item in settings]
            thread["service_tiers"] = list(dict.fromkeys(tiers))
            own_turns = {e["payload"]["turn_id"] for e in events if e["type"] == "token_usage_record"
                         and e["payload"]["thread_id"] == thread["thread_id"]}
            thread["own_turn_ids"] = sorted(own_turns)
            thread.update(_turn_configuration(events, own_turns, thread["database_configuration"]))
            children = {row["role"] for row in rows if row["parent_thread_id"] == thread["thread_id"]}
            result["spawn_requests"].extend(_spawns(events, thread["thread_id"], own_turns, children))
            usage, count, standard_price = _usage(events, thread, root, seen)
            tokens = dict(uncached_input=usage["input_tokens"] - usage["cached_input_tokens"],
                          cached_input=usage["cached_input_tokens"], output=usage["output_tokens"])
            thread.update(tokens=tokens, responses=count)
            all_usage[thread["thread_id"]] = usage
            priceable = priceable and standard_price and thread["provider"] == "openai" and set(tiers) == {"default"}
        if any(set(e.get("item", {}).get("receiver_thread_ids", [])) - known for e in trace):
            raise ValueError("A child seen by the CLI is missing from the team")
        if any(not request["verified"] for request in result["spawn_requests"]):
            raise ValueError("Missing linked child or unverified spawn receipt")
        root_usage = trace[-1].get("usage", {})
        if trace[-1]["type"] != "turn.completed" or not REQUIRED_COUNTS.issubset(root_usage):
            raise ValueError("Missing final root usage in CLI trace")
        for k, v in root_usage.items():
            if (k in REQUIRED_COUNTS or k in all_usage[root]) and all_usage[root].get(k) != v:
                raise ValueError("Root usage disagrees with CLI trace")
        result["delegated"] = len(rows) > 1
        result["tokens"] = {key: sum(t["tokens"][key] for t in result["threads"]) for key in TOKEN_FIELDS}
        if not priceable or not prices.get("basis"):
            raise ValueError("Tariff requires an observed default OpenAI tier, short context, zero cache writes and a price basis")
        cost = Decimal(0)
        for thread in result["threads"]:
            amount = _price(thread["tokens"], prices["rates"][thread["model"]])
            thread["cost_usd"] = format(amount, "f")
            cost += amount
        result["cost_usd"] = format(cost, "f")
    except (OSError, sqlite3.Error, KeyError, ValueError, TypeError, InvalidOperation) as exc:
        result["accounting_error"] = str(exc)


def preflight():
    """Check local setup before recording or submitting any participant request."""
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    if any((codex_home / name).is_file() and (codex_home / name).stat().st_size
           for name in ("AGENTS.md", "AGENTS.override.md")):
        raise ValueError("Global AGENTS instructions detected. Use a clean authenticated CODEX_HOME.")
    return subprocess.check_output(["codex", "--version"], text=True).strip()


def run_codex(directory, workspace, prompt, model, effort, prices, client_version=None):
    """Launch exactly one root on explicitly supplied inputs. No application-level retries."""
    directory, workspace = Path(directory).resolve(), Path(workspace).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    client_version = client_version or preflight()
    state = directory / "state"
    state.mkdir()  # Never reuse state or overwrite a previous physical attempt.
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()
    cmd = _command(directory, workspace, model, effort, codex_home)
    # Keep authentication, network and host security policy. Discard desktop/parent
    # session identifiers that do not belong to a new standalone CLI request.
    parent_context = {"CODEX_SESSION_ID", "CODEX_THREAD_ID", "CODEX_TOOL_CALL_ID",
                      "CODEX_INTERNAL_ORIGINATOR_OVERRIDE", "CODEX_APP_TOOLS_PIPE_PATH"}
    env = {k: v for k, v in os.environ.items() if k not in parent_context}
    env["CODEX_SQLITE_HOME"] = str(state)
    result = dict(requested_model=model, requested_effort=effort, client_version=client_version, exit_code=None,
                  command=cmd)
    started = time.monotonic()
    result["started_utc"] = datetime.now(timezone.utc).isoformat()
    try:
        with (directory / "trace.jsonl").open("x") as trace, (directory / "stderr.txt").open("x") as err:
            completed = subprocess.run(cmd, input=prompt, text=True, cwd=workspace, env=env, stdout=trace,
                                       stderr=err, timeout=600)
            result["exit_code"] = completed.returncode
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        result["client_error"] = str(exc)
    result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    collect(directory, state / "state_5.sqlite", result, prices)
    (directory / "evidence.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
