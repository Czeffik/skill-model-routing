"""Render physical Codex attempts, including failed and unverified requests."""

from collections import Counter, defaultdict
from decimal import Decimal


TOKEN_FIELDS = ("uncached_input", "cached_input", "output")


def _quantity(value):
    if value is None:
        return "unknown"
    return format(value, "f") if isinstance(value, Decimal) else str(value)


def _table(headers, records):
    def line(cells):
        values = (str(cell).replace("|", r"\|").replace("\n", " ") for cell in cells)
        return "| " + " | ".join(values) + " |"

    return "\n".join([line(headers), line(["---"] * len(headers)), *map(line, records)])


def _sum_complete(values):
    values = list(values)
    if not values or any(value is None for value in values):
        return None
    return sum(Decimal(str(value)) for value in values)


def _tokens(row):
    usage = row.get("tokens") or {}
    return [usage.get(field) for field in TOKEN_FIELDS]


def _cost(attempts):
    return _sum_complete(row.get("cost_usd") for row in attempts)


def _expected_execution(row):
    if row["phase"] == "calibration":
        return "direct (explicit skill)"
    if not row["arm"].startswith("C-") or not row["expected_skill"] or not row.get("recommended"):
        return "ordinary"
    model = row["recommended"]
    effort = row.get("recommended_effort", row["effort"])
    if (row["model"], row["effort"]) == (model, effort):
        return "stay"
    return f"delegate to {model} ({effort})"


def _review_value(routing, field):
    entry = routing.get(field)
    if isinstance(entry, dict) and isinstance(entry.get("evidence"), str) and entry["evidence"].strip():
        return entry.get("value")
    return None


def _flag(value):
    if value is True:
        return "yes"
    if value is False:
        return "no"
    return "unknown"


def _config(model, effort):
    if model is None and effort is None:
        return "unknown"
    return f"{model or 'unknown'} ({effort or 'unknown'})"


def _observed_row(row):
    observations = row.get("observations") or {}
    evidence = observations.get("evidence") or {}
    routing = observations.get("routing") or {}
    root = evidence.get("root_id")
    threads = evidence.get("threads") or []
    parent = next((t for t in threads if root and t.get("thread_id") == root), {})
    model, effort = parent.get("model"), parent.get("effort")
    start = "unknown"
    if (model and model != row["model"]) or (effort and effort != row["effort"]):
        start = "mismatch"
    elif model and effort:
        start = "match"

    delegated = evidence.get("delegated")
    empty = "none" if delegated is False else "unknown"
    request_records = evidence.get("spawn_requests")
    requests = [_config(r.get("requested_model"), r.get("requested_effort"))
                for r in request_records or []]
    children = [_config(t.get("model"), t.get("effort"))
                for t in threads if root and t.get("thread_id") and t["thread_id"] != root]

    skill_loads = _review_value(routing, "skill_loads")
    skills = "unknown"
    if isinstance(skill_loads, list) and all(isinstance(s, dict) and s.get("skill") and
                                             s.get("thread_id") for s in skill_loads):
        skills = ", ".join(f"{s['skill']} ({s['thread_id']})" for s in skill_loads) or "none"

    return [
        row["id"], _config(model, effort), start, _flag(delegated),
        ", ".join(requests) or (empty if request_records is not None else "unknown"),
        ", ".join(children) or empty, skills, _flag(_review_value(routing, "meta_first")),
        _flag(_review_value(routing, "recommendation_lookup")), _review_value(routing, "fallback_reason") or "unknown",
    ]


def _metrics(rows):
    attempts = [row for row in rows if row["task"] != "planned"]
    tasks = Counter(row["task"] for row in attempts)
    count = len(attempts)
    planned = len(rows) - count
    if not count:
        return [planned, 0, "planned", "planned", "planned", "planned", "planned", "planned", "planned"]

    passes = tasks["pass"]
    rate = f"{passes}/{count} ({100 * passes / count:.1f}%)"
    cost = _cost(attempts)
    per_pass = None if cost is None or passes == 0 else cost / passes
    elapsed = _sum_complete(row.get("elapsed_seconds") for row in attempts)
    latency = f"{elapsed / count:.3f}" if elapsed is not None else "unknown"
    tokens = _sum_complete(value for row in attempts for value in _tokens(row))
    routes = Counter(row["route"] for row in attempts)
    return [
        planned,
        count,
        rate,
        f'{tasks["fail"]} / {tasks["unverified"]}',
        " / ".join(str(routes[route]) for route in ("hit", "miss", "unknown", "n/a")),
        latency,
        _quantity(tokens),
        _quantity(cost),
        f"{per_pass:.8g}" if per_pass is not None else "unknown",
    ]


def summary(rows):
    """Return Markdown. Each row represents one complete parent request or a planned request."""
    rows = list(rows)
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate attempt ID in report")

    by_arm = defaultdict(list)
    by_phase = defaultdict(list)
    details = []
    for row in rows:
        phase = row["phase"]
        by_arm[(phase, row["group"], row["arm"], row["model"])].append(row)
        by_phase[phase].append(row)
        economics = [*_tokens(row), row.get("elapsed_seconds"), row.get("cost_usd")]
        details.append([
            row["id"], phase, row["group"], row["case"], row["arm"], row["model"],
            row["effort"], row["expected_skill"] or "none", _expected_execution(row), row["task"], row["route"],
            *("planned" if row["task"] == "planned" else _quantity(value) for value in economics),
        ])

    arms = [list(key) + _metrics(by_arm[key]) for key in sorted(by_arm)]
    stages = []
    for phase in sorted(by_phase):
        group = by_phase[phase]
        attempts = [row for row in group if row["task"] != "planned"]
        cost = _quantity(_cost(attempts)) if attempts else "planned"
        stages.append([phase, len(group) - len(attempts), len(attempts), cost])

    return "\n\n".join([
        "## Attempts",
        _table(
            ["ID", "Phase", "Group", "Case", "Arm", "Requested parent", "Effort", "Expected target",
             "Expected execution", "Task", "Route", "Uncached input", "Cached input", "Output", "Seconds", "USD"],
            details,
        ),
        "## Observed routing",
        "Each attempted request stays in its assigned arm. A mismatch or unknown start in B "
        "limits what that attempt establishes about the recommended configuration.",
        _table(
            ["ID", "Observed parent (effort)", "Start vs request", "Delegated", "Requested child (effort)",
             "Observed child (effort)", "Loaded skills (thread)", "Router first", "Recommendation read", "Fallback reason"],
            [_observed_row(row) for row in rows if row["task"] != "planned"],
        ),
        "## Costs and outcomes by starting configuration",
        "For a different starting model, compare A-other with B and C-other. "
        "For a matching start, B also serves as the ordinary-session baseline for C-match. "
        "Each B request appears once in the totals.",
        _table(
            ["Phase", "Group", "Arm", "Requested parent", "Planned", "Attempted",
             "Pass / attempted", "Fail / unverified", "Route hit / miss / unknown / n/a",
             "Mean seconds", "Total tokens", "Total USD", "USD per pass"],
            arms,
        ),
        "USD per pass divides the cost of all attempted requests in the row by the number "
        "of passes. A missing measurement makes its aggregate unknown. Zero passes also "
        "make USD per pass unknown. Total tokens sum uncached input, cached input and output.",
        "## Experimental spend by phase",
        "These totals count physical requests across the experiment. The arm rows above "
        "give the cost of serving a request under each policy.",
        _table(["Phase", "Planned", "Attempted", "Total USD"], stages),
    ]) + "\n"
