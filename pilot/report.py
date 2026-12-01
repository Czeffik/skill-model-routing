"""Report recorded Codex attempts. Run this module to write a batch's offline HTML."""

from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory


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


def _cost(attempts, field="cost_usd"):
    return _sum_complete(row.get(field) for row in attempts)


def _cache_hit(row):
    observed = row.get("cache_hit")
    if observed is not None:
        return observed
    # Older batches already recorded reconciled team-wide cache reads.
    cached = (row.get("tokens") or {}).get("cached_input")
    return cached > 0 if cached is not None else None


def _expected_execution(row):
    if row["phase"] == "calibration":
        return "direct (explicit skill)"
    if row["arm"] == "C-absent" and row["expected_skill"]:
        return "stay (no recommendation)"
    if "profile" in row and row["arm"].startswith("C-") and not row["expected_skill"]:
        return "router first, then stay without a target"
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
        return [planned, 0] + ["planned"] * 8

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
        f"{cost / count:.8g}" if cost is not None else "unknown",
    ]


def _cache_metrics(rows):
    attempts = [row for row in rows if row["task"] != "planned"]
    if not attempts:
        return ["planned"] * 5
    hits = Counter(_cache_hit(row) for row in attempts)
    known = hits[True] + hits[False]
    frequency = f"{hits[True]}/{known} ({100 * hits[True] / known:.1f}%)" if known else "unknown"
    uncached = _sum_complete(_tokens(row)[0] for row in attempts)
    cached = _sum_complete(_tokens(row)[1] for row in attempts)
    share = "unknown"
    if cached is not None and uncached is not None and cached + uncached > 0:
        share = f"{100 * cached / (cached + uncached):.1f}%"
    peaks = [row.get("peak_input_tokens") for row in attempts]
    peak = max(peaks) if None not in peaks else None
    return [frequency, hits[None], share, _quantity(peak), _quantity(_cost(attempts, "cost_no_cache_usd"))]


def _savings(baseline, present):
    """Compare the same planned workload only after every request has been attempted."""
    if any(row["task"] == "planned" for row in baseline + present):
        return "pending"
    def workload(rows):
        return Counter((row["case"], row.get("repeat")) for row in rows)
    if not baseline or workload(baseline) != workload(present):
        return "unmatched"
    costs = []
    for arm in (baseline, present):
        cost = _cost(arm)
        passes = sum(row["task"] == "pass" for row in arm)
        if cost is None or not passes:
            return "unknown"
        costs.append(cost / passes)
    return f"{costs[0] - costs[1]:.8g}"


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
        economics = [*_tokens(row), row.get("elapsed_seconds"), row.get("cost_usd"),
                     _flag(_cache_hit(row)), row.get("peak_input_tokens"), row.get("cost_no_cache_usd")]
        details.append([
            row["id"], phase, row["group"], row["case"], row["arm"], row["model"],
            row["effort"], row["expected_skill"] or "none", _expected_execution(row), row["task"], row["route"],
            *("planned" if row["task"] == "planned" else _quantity(value) for value in economics),
        ])

    # Keep the conditions for the same starting model next to each other.
    keys = sorted(by_arm, key=lambda key: (key[0], key[1], key[3], key[2]))
    arms = [list(key) + _metrics(by_arm[key]) for key in keys]
    comparisons = []
    for phase, group, arm, model in keys:
        if phase == "evaluation" and arm == "C-present":
            present = by_arm[phase, group, arm, model]
            absent = by_arm.get((phase, group, "C-absent", model), [])
            ordinary = by_arm.get((phase, group, "A", model), []) or by_arm.get((phase, group, "B", model), [])
            comparisons.append([group, model, _savings(absent, present), _savings(ordinary, present)])
    stages = []
    for phase, group in [*sorted(by_phase.items()), ("All phases", rows)]:
        attempts = [row for row in group if row["task"] != "planned"]
        costs = [_quantity(_cost(attempts, field)) if attempts else "planned"
                 for field in ("cost_usd", "cost_no_cache_usd")]
        stages.append([phase, len(group) - len(attempts), len(attempts), *costs])

    comparison_section = []
    if comparisons:
        comparison_section = [
            "## Savings per accepted task",
            "Each cell subtracts C-present USD per pass from its comparator at the same starting model. "
            "Positive values indicate savings. Each comparison includes routing misses, failed answers "
            "and unverified answers. The workloads must cover the same cases and repetitions.",
            _table(["Group", "Requested parent", "USD saved vs C-absent", "USD saved vs ordinary (A or B)"],
                   comparisons),
        ]

    return "\n\n".join([
        "## Attempts",
        _table(
            ["ID", "Phase", "Group", "Case", "Arm", "Requested parent", "Effort", "Expected target",
             "Expected execution", "Task", "Route", "Uncached input", "Cached input", "Output", "Seconds", "USD",
             "Cache hit", "Peak input tokens", "Hypothetical full-price USD"],
            details,
        ),
        "## Observed routing",
        "Each attempted request stays in its assigned arm. A mismatch or unknown start in B "
        "limits what that attempt establishes about the recommended configuration.",
        _table(
            ["ID", "Observed parent (effort)", "Start vs request", "Delegated", "Requested child (effort)",
             "Observed child (effort)", "Loaded skills (thread)", "Router first", "Recommendation map checked", "Fallback reason"],
            [_observed_row(row) for row in rows if row["task"] != "planned"],
        ),
        "## Costs and outcomes by starting configuration",
        "B starts directly on the selected configuration and also serves as its ordinary-session baseline. "
        "Each B request appears once in the totals.",
        _table(
            ["Phase", "Group", "Arm", "Requested parent", "Planned", "Attempted",
             "Pass / attempted", "Fail / unverified", "Route hit / miss / unknown / n/a",
             "Mean seconds", "Total tokens", "Total USD", "USD per pass", "Mean USD per attempt"],
            arms,
        ),
        "USD per pass divides the cost of all attempted requests in the row by the number "
        "of passes. A missing measurement makes its aggregate unknown. Zero passes also "
        "make USD per pass unknown. Total tokens sum uncached input, cached input and output.",
        *comparison_section,
        "## Cache and context by starting configuration",
        "A hit means at least one cached input token anywhere in the request. Hit frequency uses attempts "
        "with known hit status. The cached input share divides total cached tokens by all input tokens. "
        "Peak input is the largest input token count for one model response across the parent and children. "
        "Fixed-traffic uncached USD reprices the observed token traffic at full input rates. Real executions "
        "with caching disabled can produce different traffic and latency.",
        _table(["Phase", "Group", "Arm", "Requested parent", "Hits / known", "Unknown hit status",
                "Cached input share", "Peak input tokens", "Hypothetical full-price USD"],
               [list(key) + _cache_metrics(by_arm[key]) for key in keys]),
        "## Experimental spend by phase",
        "These totals count physical requests across the experiment. The arm rows above "
        "give the cost of serving a request under each policy.",
        _table(["Phase", "Planned", "Attempted", "Total USD", "Hypothetical full-price USD"], stages),
    ]) + "\n"


def read_batch(batch):
    """Prefer live stages to a preparation scenario. All inputs come from the saved evidence."""
    from run import collect, read

    batch = Path(batch).resolve()
    stages = []
    for phase in ('calibration', 'evaluation'):
        stage = batch / phase
        plan_file = stage / 'plan.json'
        if not plan_file.is_file():
            continue
        plan = read(plan_file)
        rows = collect(stage)
        for row in rows:
            path = stage / row['id']
            answer = path / 'answer.txt'
            if 'profile' not in row:
                # Legacy text attempts carried manual criteria and no persisted sent message.
                review_file = path / 'review.json'
                review = read(review_file) if review_file.is_file() else {}
                if review.get('attempt_id') != row['id']:
                    review = {}
                row['criteria'] = review.get('criteria', [])
                if 'observations' in row:
                    row['observations']['routing'] = review.get('routing') or {}
                prefix = '$' + row['expected_skill'] + '\n\n' if phase == 'calibration' else ''
                row['message'] = prefix + row['prompt']
            elif row['group'] != 'control':
                capture = row.get('capture') or {}
                artifact = next((f for f in capture.get('files', []) if f['path'] == row['artifact']), None)
                if artifact:
                    data = (path / 'submission' / artifact['path']).read_bytes()
                    if hashlib.sha256(data).hexdigest() == artifact['sha256']:
                        row['submitted_source'] = data[:32768].decode('utf-8', errors='replace')
                        row['excerpt'] = len(data) > 32768
            row['answer'] = answer.read_text(encoding='utf-8', errors='replace') if answer.is_file() and not answer.is_symlink() else None
        stages.append((plan, rows))
    if not stages:
        preview_file = batch / 'preparation/plan.json'
        if not preview_file.is_file():
            raise ValueError(f'No recorded plan in {batch}')
        plan = read(preview_file)
        if not plan.get('hypothetical_winner'):
            raise ValueError('Preparation plan must name its hypothetical winner')
        stages.append((plan, [dict(item, task='planned', route='planned', answer=None)
                              for item in plan['attempts']]))

    freeze_file = batch / 'recommendation.json'
    frozen = read(freeze_file) if freeze_file.is_file() else None
    self_file = batch / 'preparation/self-checks.json'
    checks = read(self_file) if self_file.is_file() else None
    if checks is not None:
        for plan, _ in stages:
            if checks.get('profile') != plan['manifest']['profile'] or checks.get('signatures') != plan['signatures']:
                if plan.get('hypothetical_winner'):
                    raise ValueError('Verifier self-checks belong to different profile inputs')
                checks = None
                break
    return stages, frozen, checks


def markdown(batch):
    from html_report import decision

    stages, frozen, checks = read_batch(batch)
    plan = stages[0][0]
    profile = plan['manifest']['profile']
    title = f"# {profile} · {Path(batch).name}"
    if plan.get('hypothetical_winner'):
        status = f"Preparation preview. Zero model attempts. Hypothetical winner: {plan['hypothetical_winner']}."
    else:
        status = ' '.join(decision(stages, frozen))
    sections = [title, status, summary([r for _, rows in stages for r in rows])]
    if checks is not None:
        sections.extend(['## Grader self-checks', _table(
            ['Case', 'Artifact', 'Expected', 'Actual', 'Matched', 'Target check', 'Diagnostic'],
            [[r['case'], r['name'], r['expected'], r['actual'], r['matched'], r.get('check') or '',
              r.get('diagnostic') or ''] for r in checks['results']])])
    return '\n\n'.join(sections)


def write_html(batch):
    """Render a standalone file using only saved batch evidence."""
    from run import read
    from html_report import render

    batch = Path(batch).resolve()
    stages, frozen, checks = read_batch(batch)
    notes_file = batch / 'report-notes.json'
    notes = read(notes_file) if notes_file.is_file() else []
    if not isinstance(notes, list) or not all(isinstance(note, str) for note in notes):
        raise ValueError(f'{notes_file} must contain a JSON list of plain-text paragraphs')
    document = render(batch.name, stages, frozen, notes=notes, self_checks=checks)
    target = batch / 'summary.html'
    with TemporaryDirectory(dir=batch) as scratch:
        temporary = Path(scratch) / target.name
        temporary.write_text(document, encoding='utf-8')
        temporary.replace(target)
    return target


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Write a self-contained HTML report from a recorded batch.')
    parser.add_argument('--batch', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(write_html(args.batch))
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Report: {exc}\n')
