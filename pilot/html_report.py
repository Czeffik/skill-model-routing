"""Generate an offline HTML report from the recorded plans, reviews and observations."""

from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path
import re

import report


TEMPLATE = Path(__file__).with_name("report_template.html")
STATUS_MARKS = {"pass": "✓", "fail": "×", "unverified": "?", "planned": "·"}
INLINE = re.compile(r"(\*\*[^\n]+?\*\*|`[^`\n]+`)")


def text(value):
    return escape("Unknown" if value is None else str(value))


def money(value, missing="Unknown"):
    return missing if value is None else "$" + text(report._quantity(value))


def inline(value):
    """Render the common inline forms, escaping all model and reviewer text."""
    pieces = []
    pos = 0
    for match in INLINE.finditer(value):
        pieces.append(escape(value[pos:match.start()]))
        token = match.group()
        if token.startswith("**"):
            pieces.append("<strong>" + inline(token[2:-2]) + "</strong>")
        else:
            pieces.append("<code>" + escape(token[1:-1]) + "</code>")
        pos = match.end()
    pieces.append(escape(value[pos:]))
    return "".join(pieces)


def table(headers, rows, cell=text):
    heading = "".join(f'<th scope="col">{cell(h)}</th>' for h in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{cell(v)}</td>" for v in row)
        body.append(f"<tr>{cells}</tr>")
    return f"<table><thead><tr>{heading}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def answer_html(answer):
    """Display paragraphs, fences, lists and simple pipe tables; preserve other text."""
    lines = (answer or "").splitlines()
    blocks = []
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip():
            continue
        if line.startswith("```"):
            code = []
            while index < len(lines) and lines[index].strip() != "```":
                code.append(lines[index])
                index += 1
            index += 1
            blocks.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
        elif line.startswith("|"):
            group = [line]
            while index < len(lines) and lines[index].startswith("|"):
                group.append(lines[index])
                index += 1
            cells = [[c.strip() for c in s.strip().strip("|").split("|")] for s in group]
            if (len(cells) >= 2 and all(len(row) == len(cells[0]) for row in cells)
                    and all(re.fullmatch(r":?-{3,}:?", c) for c in cells[1])):
                blocks.append('<div class="answer-table">' + table(cells[0], cells[2:], inline) + "</div>")
            else:
                blocks.append("<pre>" + escape("\n".join(group)) + "</pre>")
        elif line.startswith("- "):
            items = [line[2:]]
            while index < len(lines) and lines[index].startswith("- "):
                items.append(lines[index][2:])
                index += 1
            blocks.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        else:
            paragraph = [line]
            while index < len(lines) and lines[index].strip() and not lines[index].startswith(("```", "|", "- ")):
                paragraph.append(lines[index])
                index += 1
            blocks.append("<p>" + "<br>".join(map(inline, paragraph)) + "</p>")
    return "\n".join(blocks) or "<p>Final answer unavailable.</p>"


def badge(status):
    return f'<span class="result {text(status)}">{text(status.title())}</span>'


def facts(items, css_class="facts"):
    cells = "".join(f"<div><dt>{text(k)}</dt><dd>{text(v)}</dd></div>" for k, v in items)
    return f'<dl class="{css_class}">{cells}</dl>'


def criterion_results(row):
    if "profile" in row:
        for check in (row.get("grade") or {}).get("checks", []):
            yield check["id"], check["status"], check.get("diagnostic") or ""
        return
    entries = row.get("criteria", [])
    if not isinstance(entries, list):
        entries = []
    reviews = {item["criterion"]: item for item in entries
               if isinstance(item, dict) and isinstance(item.get("criterion"), str)}
    for criterion in row.get("expectations", []):
        entry = reviews.get(criterion, {})
        citation = entry.get("evidence")
        if not isinstance(citation, str) or not citation.strip():
            citation = ""
        status = entry.get("status")
        if status not in ("pass", "fail", "unverified") or not citation:
            status = "unverified"
        yield criterion, status, citation


def grades(row):
    items = []
    for criterion, status, citation in criterion_results(row):
        if "profile" in row:
            body = code_block(citation) if citation else ""
        else:
            body = f'<p class="evidence">{inline(citation) or "No cited review."}</p>'
        items.append(f'<li><div class="criterion-head">{badge(status)}<span>{inline(criterion)}</span></div>'
                     f'{body}</li>')
    return '<ol class="criteria">' + "".join(items) + "</ol>"


def code_block(value):
    if not isinstance(value, str):
        value = json.dumps(value, indent=2, ensure_ascii=False)
    return f'<pre class="request-text">{text(value)}</pre>'


def artifact_evidence(row):
    grade = row.get("grade") or {}
    files = (row.get("capture") or {}).get("files", [])
    output = ""
    if row.get("exposure"):
        output += ("<h4>Task invalidated by grader exposure</h4>"
                   + code_block(row["exposure"]["evidence"]))
    if files:
        output += '<h4>Captured files</h4>' + table(["File", "SHA-256"], [
            [f["path"], f.get("sha256")] for f in files])
    if "submitted_source" in row:
        label = "Submitted source (first 32 KiB)" if row.get("excerpt") else "Submitted source"
        output += f'<details class="drill"><summary>{label}</summary>' + code_block(row["submitted_source"]) + '</details>'
    if grade:
        output += f'<p>{text(grade.get("reason") or "")}</p>' + grades(row)
        details = {k: v for k, v in grade.items() if k not in ("reason", "checks", "verdict")}
        if details:
            output += '<details class="drill"><summary>Verifier record</summary>' + code_block(details) + '</details>'
    else:
        output += "<p>" + ("Checks planned." if row["task"] == "planned" else "Grade unavailable.") + "</p>"
    if row["profile"] == "test-driven-development" and row["group"] != "control":
        tdd = row.get("tdd") or {}
        output += "<h4>Observed red-to-green cycle</h4><p>" + text(tdd.get("status", "unknown")) + "</p>"
        if tdd.get("reason"):
            output += '<p class="evidence">' + text(tdd["reason"]) + '</p>'
        if tdd.get("citations"):
            output += code_block(tdd["citations"])
    return output


def session(row, mixed):
    rid = text(row["id"])
    observations = row.get("observations") or {}
    evidence = observations.get("evidence") or {}
    routing = observations.get("routing") or {}
    observed = report._observed_row(row)
    data = " ".join(f'data-{key}="{text(row[key])}"' for key in ("model", "case", "task", "phase", "arm", "group"))
    label = row["case"].replace("-", " ")
    if mixed:
        label = " · ".join((row["phase"], row["group"], row["arm"], label))
    tokens = row.get("tokens") or {}
    metrics = [
        ("Requested model", row["model"]), ("Requested effort", row["effort"]),
        ("Expected execution", report._expected_execution(row)), ("Routing verdict", row["route"]),
        ("Observed parent and effort", observed[1]), ("Requested start matched", observed[2]),
        ("Delegated", observed[3]), ("Requested child and effort", observed[4]),
        ("Observed child and effort", observed[5]), ("Observed skills and threads", observed[6]),
        ("Root thread", evidence.get("root_id")), ("Router first", observed[7]),
        ("Mapping checked", observed[8]), ("Child result returned", report._flag(report._review_value(routing, "child_result_returned"))),
        ("Fallback reason", observed[9]), ("Elapsed seconds", row.get("elapsed_seconds")),
        ("Session cost (USD)", row.get("cost_usd")), ("Uncached input tokens", tokens.get("uncached_input")),
        ("Cached input tokens", tokens.get("cached_input")), ("Output tokens", tokens.get("output")),
        ("Peak input tokens per response", row.get("peak_input_tokens")),
        ("Cache hit", report._flag(report._cache_hit(row))), ("Hypothetical full-price cost (USD)", row.get("cost_no_cache_usd")),
    ]
    notes = []
    for field in ("skill_loads", "meta_first", "recommendation_lookup", "child_result_returned", "fallback_reason"):
        record = routing.get(field)
        citation = record.get("evidence") if isinstance(record, dict) else None
        if isinstance(citation, str) and citation.strip():
            notes.append(f'<p class="evidence">{inline(citation)}</p>')
    if evidence.get("evidence_recovery"):
        notes.append('<p class="evidence">Accounting was recovered from the original session records.</p>')
    cost = money(row.get("cost_usd"), "Planned" if row["task"] == "planned" else "Unknown")
    grading = artifact_evidence(row) if "profile" in row else grades(row)
    answer = row.get("answer")
    answer_body = "<p>Empty final message.</p>" if answer == "" else answer_html(answer)
    return f'''<details class="session" id="{rid}" {data}>
<summary><span class="sid">{rid}</span><span class="session-name"><strong>{text(row["model"])}</strong><small>{text(label)}</small></span>
{badge(row["task"])}<span class="session-cost">{cost}</span><span class="arrow" aria-hidden="true"></span></summary>
<div class="session-body"><div class="audit-cols"><section class="answer"><h3>Final answer</h3>{answer_body}</section>
<section><h3>{"Acceptance evidence" if "profile" in row else "Grading criteria"}</h3>{grading}</section></div>
<details class="drill"><summary>Original request</summary><pre class="request-text">{text(row["message"])}</pre></details>
<details class="drill"><summary>Routing and cost evidence</summary>{facts(metrics)}{''.join(notes)}</details></div></details>'''


def decision(stages, frozen):
    if frozen:
        return "Recommendation frozen.", f'The recorded recommendation is {frozen["model"]} at {frozen["effort"]} effort.'
    for plan, rows in stages:
        calibration = [r for r in rows if r["phase"] == "calibration"]
        if not calibration:
            continue
        grouped = defaultdict(list)
        for r in calibration:
            grouped[r["model"]].append(r)
        if any(r["task"] in ("planned", "unverified") or r["route"] != "hit" or
               r.get("client_version") != plan["client_version"] for r in calibration):
            return "Calibration incomplete.", "The decision requires verified task results, confirmed direct skill use and matching client configurations."
        if (set(grouped) != set(plan["config"]["models"]) or
                any(len(group) != plan["config"]["repetitions"] for group in grouped.values())):
            return "Calibration incomplete.", "The plan requires attempts from every configured model."
        qualifying = [group for group in grouped.values() if all(r["task"] == "pass" for r in group)]
        if not qualifying:
            detail = "Qualification requires passing every calibration request on the same model."
            group_sizes = {len(group) for group in grouped.values()}
            if len(group_sizes) == 1:
                best = max(sum(r["task"] == "pass" for r in group) for group in grouped.values())
                detail += f" The best result was {best} of {group_sizes.pop()}."
            return "No model qualified.", detail
        if any(report._cost(group) is None for group in qualifying):
            return "Calibration incomplete.", "Ranking every qualifying model requires a complete cost for each of its sessions."
        return "Ready to freeze.", "The reviewed attempts meet the acceptance and cost requirements. The batch has no recorded frozen recommendation."
    return "Batch results.", "The session explorer shows every planned and attempted request."


def model_matrix(grouped, mixed):
    rows = []
    for (phase, group, arm, model, effort), trials in grouped.items():
        attempted = [r for r in trials if r["task"] != "planned"]
        passes = sum(r["task"] == "pass" for r in attempted)
        total = report._cost(attempted)
        full = report._cost(attempted, "cost_no_cache_usd")
        per_pass = format(total / passes, ".8g") if total is not None and passes else None
        missing = "Unknown" if attempted else "Planned"
        marks = []
        for trial in trials:
            state = trial["task"]
            rid = trial["id"]
            label = ", ".join((rid, model, trial["case"], state))
            marks.append(f'<a class="trial-link {text(state)}" href="#{text(rid)}" aria-label="{text(label)}" '
                         f'title="{text(label)}">{STATUS_MARKS[state]} {text(rid.split("-")[-1])}</a>')
        values = (("total", total), ("per-pass", per_pass), ("full-price", full))
        attributes = " ".join(f'data-{k}="{text(v) if v is not None else ""}"' for k, v in values)
        subtitle = " · ".join((phase, group, arm, effort)) if mixed else effort
        rows.append(f'''<div class="model-row" data-model="{text(model)}" data-passes="{passes}" data-missing="{missing}" {attributes}>
<strong class="model-id">{text(model)}<small>{text(subtitle)}</small></strong><div class="marks">{''.join(marks)}</div>
<span class="fraction">{str(passes) + "/" + str(len(attempted)) if attempted else "Planned"}</span><div class="cost-cell"><div class="track" aria-hidden="true"><span class="fill"></span></div>
<span class="money">{money(total, missing)}</span></div></div>''')
    return "\n".join(rows)


def case_cards(rows):
    by_case = defaultdict(list)
    for r in rows:
        by_case[r["phase"], r["group"], r["case"]].append(r)
    cards = []
    for (phase, group, case), trials in by_case.items():
        attempted = [r for r in trials if r["task"] != "planned"]
        passes = sum(r["task"] == "pass" for r in attempted)
        failures = Counter(criterion for row in attempted for criterion, status, _ in criterion_results(row)
                           if status == "fail")
        common = ""
        if failures:
            criterion, count = failures.most_common(1)[0]
            common = f"<p>{count} failed on the most frequently missed criterion. {inline(criterion)}</p>"
        row = trials[0]
        contract = ""
        if "profile" in row:
            fields = [("Grader", row.get("grader")), ("Required output", row["artifact"])]
            if row.get("starter"):
                fields.append(("Starter directory", row["starter"]))
            contract = ('<details class="drill contract"><summary>Request and grading contract</summary>'
                        + code_block(row["message"]) + facts(fields))
            if row.get("starter_source") is not None:
                contract += "<h4>Starter</h4>" + code_block(row["starter_source"])
            if row.get("checks"):
                contract += "<h4>Required checks</h4>" + code_block(row["checks"])
            contract += "</details>"
        outcome = f"{passes} / {len(attempted)} passed" if attempted else "Planned"
        cards.append(f'<div class="case"><h3>{text(case)}</h3><span class="case-count">{outcome}</span>'
                     f'<p>{text(row.get("split", phase).title())} · {text(group)}</p>{common}{contract}</div>')
    return "".join(cards)


def aggregates(grouped, rows):
    """Keep the per-condition and cost-per-accepted-task measures aligned with the text report."""
    outcomes = []
    cache = []
    savings = []
    for (phase, group, arm, model, effort), trials in sorted(grouped.items()):
        key = (phase, group, arm, model, effort)
        outcomes.append([*key, *report._metrics(trials)])
        cache.append([*key, *report._cache_metrics(trials)])
        if phase == "evaluation" and arm == "C-present":
            absent = grouped.get((phase, group, "C-absent", model, effort), [])
            direct = grouped.get((phase, group, "A", model, effort), []) or grouped.get((phase, group, "B", model, effort), [])
            savings.append([group, model, effort, report._savings(absent, trials), report._savings(direct, trials)])
    group_cols = ["Phase", "Group", "Arm", "Model", "Effort"]
    tables = [
        ("Outcomes and costs by configuration", [*group_cols, "Planned", "Attempted", "Passed",
         "Failed / unverified", "Route hit / miss / unknown / n/a", "Mean seconds", "Tokens",
         "Total USD", "USD per pass", "Mean USD"], outcomes),
        ("Cache and context", [*group_cols, "Cache hits / known", "Unknown hit status", "Cached input share",
         "Peak input tokens", "Hypothetical full-price USD"], cache),
    ]
    if savings:
        tables.append(("Savings per accepted task", ["Group", "Model", "Effort",
                       "USD saved vs C-absent", "USD saved vs ordinary (A or B)"], savings))
    spend = []
    phases = defaultdict(list)
    for row in rows:
        phases[row["phase"]].append(row)
    for phase, trials in [*phases.items(), ("All phases", rows)]:
        attempts = [r for r in trials if r["task"] != "planned"]
        costs = [report._quantity(report._cost(attempts, key)) if attempts else "planned"
                 for key in ("cost_usd", "cost_no_cache_usd")]
        spend.append([phase, len(trials) - len(attempts), len(attempts), *costs])
    tables.append(("Spend by phase", ["Phase", "Planned", "Attempted", "Total USD", "Hypothetical full-price USD"], spend))
    return "".join(f'<section class="aggregate"><h3>{title}</h3>{table(headers, records)}</section>'
                   for title, headers, records in tables)


def filter_control(field, label, rows):
    options = sorted({r[field] for r in rows})
    control_id = "outcome" if field == "task" else field
    values = "".join(f'<option value="{text(v)}">{text(v)}</option>' for v in options)
    return (f'<label class="field"><span>{label}</span><select id="{control_id}-filter" data-field="{field}">'
            f'<option value="">All</option>{values}</select></label>')


def preparation_schedule(rows, winner):
    counts = Counter((r["phase"], r["group"] == "control", r["arm"]) for r in rows)
    calibration = sum(n for (phase, _, _), n in counts.items() if phase == "calibration")
    ordinary = counts["evaluation", False, "A"] + counts["evaluation", False, "B"]
    records = [
        ("Calibration", calibration, "Three distinct coding requests per configured model"),
        ("Ordinary held-out", ordinary, "The winner's ordinary requests also supply baseline B"),
        ("C-absent held-out", counts["evaluation", False, "C-absent"], "Router with an empty mapping"),
        ("C-present held-out", counts["evaluation", False, "C-present"], "Same router with the frozen entry"),
        ("Neutral controls", sum(n for (_, control, _), n in counts.items() if control),
         "Each neutral request uses the same assigned start across all three conditions"),
    ]
    return ('<section class="section" id="schedule"><h2>Conditional schedule</h2>'
            f'<p class="sub">This profile stops after {calibration} requests if no model qualifies. '
            f'The {len(rows)}-request scenario below assumes {text(winner)} qualifies and wins. '
            'Across both independent profiles, zero, one or two winners yield 42, 111 or 180 requests.</p>'
            + table(["Stage and workload", "Requests", "Assignment"], records) + '</section>')


def verifier_section(checks):
    if checks is None:
        return ""
    records = checks["results"]
    rows = []
    for r in records:
        detail = facts([("Case", r["case"]), ("Control", r["kind"]), ("Expected verdict", r["expected"]),
                        ("Actual verdict", r["actual"]), ("Target check", r.get("check")),
                        ("Artifact", r.get("artifact")), ("SHA-256", r.get("sha256"))])
        if r.get("diagnostic"):
            detail += code_block(r["diagnostic"])
        grade = r.get("grade", {})
        failed = [check for check in grade.get("checks", []) if check["status"] == "fail"]
        if failed:
            detail += "<h4>Rejected checks</h4>" + table(["Observed check ID", "Diagnostic source"], [
                (check["id"], check.get("source") or grade.get("grader")) for check in failed])
        matched = "Matched" if r["matched"] else "Mismatch"
        rows.append(f'<details class="drill self-check" data-kind="{text(r["kind"])}">'
                    f'<summary>{text(r["case"])} · {text(r["name"])} <small>{matched}</small></summary>{detail}</details>')
    count = sum(r["matched"] for r in records)
    return ('<section class="section" id="self-checks"><h2>Grader self-checks</h2>'
            f'<p class="sub">{count} of {len(records)} controls matched their expected verifier result. '
            'These local artifacts exercise the grader independently of model attempts and spend.</p>'
            + "".join(rows) + '</section>')


def render(batch_name, stages, frozen=None, notes=None, self_checks=None):
    """Report on recorded stages. Rendering never starts a session or freezes a decision."""
    rows = [r for plan, stage_rows in stages for r in stage_rows]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate attempt ID in report")
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["phase"], r["group"], r["arm"], r["model"], r["effort"]].append(r)
    mixed = len({key[:3] for key in grouped}) > 1
    attempted = [r for r in rows if r["task"] != "planned"]
    task_attempts = [r for r in attempted if r["group"] != "control"]
    plan = stages[0][0]
    preview_winner = plan.get("hypothetical_winner")
    if preview_winner:
        headline, detail = "Preparation preview.", "Zero model attempts. Calibration and held-out results are unmeasured."
    else:
        headline, detail = decision(stages, frozen)
    controls = [("model", "Model"), ("case", "Case"), ("task", "Outcome")]
    if mixed:
        controls.extend([("phase", "Phase"), ("group", "Group"), ("arm", "Arm")])
    source_facts = [("Client", plan["client_version"]), ("Profile", plan["manifest"]["profile"]),
                    ("Upstream revision", plan["manifest"]["revision"])]
    toolchain = plan["signatures"].get("toolchain")
    toolchain_details = ('<details class="drill"><summary>Pinned verifier toolchain</summary>'
                         + code_block(toolchain) + '</details>') if toolchain else ""
    dates = sorted({e["started_utc"][:10] for row in rows
                    if (e := (row.get("observations") or {}).get("evidence") or {}).get("started_utc")})
    if dates:
        source_facts.insert(0, ("Recorded session dates (UTC)", ", ".join(dates)))
    method = (facts(source_facts, "meta-values") + f'<p>{text(plan["config"]["prices"]["basis"])}</p>'
              '<p>Each session represents one complete user request, including any children. The estimated cost uses '
              'recorded cache usage. Full-input repricing applies a hypothetical tariff to the same traffic. '
              'A missing observation leaves the corresponding aggregate unknown.</p>' + toolchain_details
              + aggregates(grouped, rows))
    values = {
        "BATCH": text(batch_name), "PROFILE": text(plan["manifest"]["profile"]),
        "HEADLINE": text(headline), "DECISION": text(detail), "COUNT": str(len(rows)),
        "RATE": (f'{sum(r["task"] == "pass" for r in task_attempts)} <span class="denom">/ {len(task_attempts)}</span>'
                 if task_attempts else "Planned"),
        "TOTAL": money(report._cost(attempted), "Unknown" if attempted else "Planned"),
        "SCHEDULE": preparation_schedule(rows, preview_winner) if preview_winner else "",
        "SELFCHECKS": verifier_section(self_checks),
        "VERIFIERLINK": '<a href="#self-checks">Grader</a>' if self_checks is not None else "",
        "MODELS": model_matrix(grouped, mixed), "CASES": case_cards(rows),
        "FILTERS": "\n".join(filter_control(field, label, rows) for field, label in controls),
        "SESSIONS": "\n".join(session(r, mixed) for r in rows), "METHOD": method,
        "NOTES": ('<details class="review-notes" id="review-notes"><summary>Review notes '
                  '<small>Retrospective analysis</small></summary>'
                  + "".join(f"<p>{text(p)}</p>" for p in notes) + "</details>") if notes else "",
    }
    # Substitute once so placeholder-like text in a participant answer remains literal.
    return re.sub(r"@@([A-Z]+)@@", lambda m: values[m[1]], TEMPLATE.read_text(encoding="utf-8"))
