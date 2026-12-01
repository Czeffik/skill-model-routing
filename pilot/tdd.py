"""Validate reviewer-cited, ordered participant evidence for a Python red-to-green cycle."""

import json
import re
import shlex
from pathlib import Path


def unknown(reason):
    return {"status": "unknown", "reason": reason, "citations": []}


def _item(event, source, thread):
    if source == "trace" and event.get("type") == "item.completed" and event.get("thread_id", thread) == thread:
        return event.get("item") or {}
    payload = event.get("payload") or {}
    if (source == "rollout" and event.get("type") == "event_msg" and
            payload.get("type") == "item_completed" and payload.get("thread_id") == thread):
        return payload.get("item") or {}
    return {}


def _unittest_command(item):
    if item.get("type") not in ("CommandExecution", "command_execution"):
        return None
    cmd = item.get("command", [])
    args = shlex.split(cmd) if isinstance(cmd, str) else cmd
    if len(args) == 3 and args[1] in ("-c", "-lc") and Path(args[0]).name in ("sh", "bash", "zsh"):
        args = shlex.split(args[2])
    if (len(args) >= 3 and re.fullmatch(r"python(?:3(?:\.\d+)?)?", Path(args[0]).name)
            and args[1:3] == ["-m", "unittest"] and item.get("status") in ("completed", "failed")
            and all(re.fullmatch(r"[a-zA-Z0-9._/=*-]+", arg) for arg in args[1:])):
        return args
    return None


def _change(item, evidence):
    if item.get("type") not in ("FileChange", "file_change") or item.get("status") != "completed":
        return False
    changes = item.get("changes")
    if isinstance(changes, list) and len(changes) == 1:
        path, kind = changes[0]["path"], changes[0]["kind"]
    elif isinstance(changes, dict) and len(changes) == 1:
        path, kind = next(iter(changes.items()))
    else:
        return False
    valid = {Path("solution.py")}
    command = evidence.get("command") or []
    if "--cd" in command:
        valid.add(Path(command[command.index("--cd") + 1]) / "solution.py")
    if isinstance(kind, dict):
        kind = kind.get("type")
    return kind in ("update", "add") and Path(path) in valid


def observe(directory, case, review, evidence):
    """Only certify a named failing behavior, a production edit, and its passing rerun."""
    record = review.get("tdd") or {}
    try:
        thread = record.get("thread_id")
        if not isinstance(thread, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", thread):
            return unknown("No participant thread cited")
        source = record.get("source", "rollout")
        if source == "trace" and thread == evidence.get("root_id"):
            path = Path("trace.jsonl")
        elif source == "rollout" and any(t.get("thread_id") == thread and t.get("rollout") == f"rollouts/{thread}.jsonl"
                                         for t in evidence.get("threads", [])):
            path = Path("rollouts") / f"{thread}.jsonl"
        else:
            return unknown("Source does not belong to the cited thread")
        red, change, green = (record[k] for k in ("red", "change", "green"))
        if any(type(n) is not int for n in (red, change, green)) or not 1 <= red < change < green:
            return unknown("A red, change and green sequence requires three ordered line numbers")
        assertion, behavior = record["assertion"], record["behavior"]
        if not re.fullmatch(r"(?:\w+\.)+test_\w+", assertion) or not behavior.strip():
            return unknown("A named unittest and a description of its requested behavior are required")
        records = {}
        with (directory / path).open(encoding="utf-8") as lines:
            for n, line in enumerate(lines, 1):
                if n > green:
                    break
                if n < red:
                    continue
                item = _item(json.loads(line), source, thread)
                if n in (red, change, green):
                    records[n] = item
                elif item.get("type") in ("FileChange", "file_change", "CommandExecution", "command_execution"):
                    return unknown("Other participant operations interrupt the cited sequence")
        before, after = records[red], records[green]
        cmd = _unittest_command(before)
        if not cmd or cmd != _unittest_command(after) or before.get("cwd") != after.get("cwd"):
            return unknown("The same participant unittest command was not recorded twice")
        if before.get("exit_code") != 1 or after.get("exit_code") != 0 or not _change(records[change], evidence):
            return unknown("A failed command, a production edit and a successful rerun were not verified")

        cls, method = assertion.rsplit(".", 1)
        # unittest's verbose display includes the method in parentheses on some Python versions.
        label = re.escape(method) + r" \(" + re.escape(cls) + r"(?:\." + re.escape(method) + r")?\)"
        before_log = before.get("aggregated_output", "")
        after_log = after.get("aggregated_output", "")
        failure = re.search(r"^FAIL: " + label + r"$([\s\S]*?)(?=\n={10,}|\n-{10,}\nRan |\Z)", before_log, re.M)
        if (not failure or not re.search(r"^AssertionError\b", failure[1], re.M) or
                not re.search(r"\b" + re.escape(case["function"]) + r"\s*\(", failure[1]) or
                not re.search("^" + label + r" \.\.\. FAIL$", before_log, re.M) or
                not re.search("^" + label + r" \.\.\. ok$", after_log, re.M)):
            return unknown("Named behavioral assertion failure and its successful rerun were not visible")
        citations = [
            {"step": "red", "ref": f"{path}:{red}", "thread": thread, "assertion": assertion,
             "behavior": behavior, "diagnostic": failure.group(0)[:1500]},
            {"step": "production edit", "ref": f"{path}:{change}", "thread": thread, "path": "solution.py"},
            {"step": "green", "ref": f"{path}:{green}", "thread": thread, "assertion": assertion,
             "command": cmd, "exit_code": 0},
        ]
        return {"status": "observed", "citations": citations}
    except (OSError, KeyError, IndexError, TypeError, ValueError, AttributeError):
        return unknown("Cited participant events are missing or incomplete")
