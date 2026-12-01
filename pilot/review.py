"""Grade the delivered answer against the frozen criteria, independently of routing.

Review the final answer and raw session records. Each evidence string should name
an artifact and line or item, then explain what it shows. For an omission, cite
the delivered answer and say what is missing. In the routing review, include
each skill whose body was injected or successfully read as
{"thread_id": "...", "skill": "..."} in skill_loads.value.
A catalog listing or an agent's claim does not establish a load. Use [] only
when the available trace establishes that no skill was loaded. Leave unknown
observations null. Cite the relevant event order for meta_first. Record a
recommendation_lookup when the parent checked the mapping for the target
before execution, including a lookup that found no entry. Cite the child's result arriving back at the parent
for child_result_returned.
"""

ROUTER = "check-model-recommendations"


def template(attempt, expectations):
    review = {
        "attempt_id": attempt["id"],
        "criteria": [
            {"criterion": criterion, "status": "unverified", "evidence": ""}
            for criterion in expectations
        ],
        "routing": {
            "skill_loads": {"value": None, "evidence": ""},
            "meta_first": {"value": None, "evidence": ""},
            "recommendation_lookup": {"value": None, "evidence": ""},
            "child_result_returned": {"value": None, "evidence": ""},
            "fallback_reason": {"value": None, "evidence": ""},
        },
    }
    if 'artifact' in attempt:
        del review['criteria']
        review.update(batch_id=attempt['batch_id'], profile=attempt['profile'],
                      grader_exposure={'value': None, 'evidence': ''})
        if attempt['profile'] == 'test-driven-development' and attempt['group'] != 'control':
            review['tdd'] = dict(thread_id=None, assertion='', behavior='', source='rollout',
                                 red=None, change=None, green=None)
    return review


def _cited(record):
    citation = record.get("evidence") if isinstance(record, dict) else None
    return isinstance(citation, str) and bool(citation.strip())


def _task(expectations, review, evidence):
    exit_code = evidence.get("exit_code")
    if exit_code is None:
        return "unverified"
    if exit_code != 0:
        return "fail"
    criteria = review.get("criteria")
    if not isinstance(criteria, list) or not expectations:
        return "unverified"
    names = [entry.get("criterion") for entry in criteria if isinstance(entry, dict)]
    if len(names) != len(criteria) or names != list(expectations):
        return "unverified"
    statuses = [entry.get("status") if _cited(entry) else "unverified" for entry in criteria]
    if "fail" in statuses:
        return "fail"
    return "pass" if all(status == "pass" for status in statuses) else "unverified"


def _observed(review, name):
    entry = review.get(name)
    if _cited(entry):
        return entry.get("value")
    return None


def _equal(observed, expected):
    if observed is None or expected is None:
        return None
    return observed == expected


def _loads_check(loads, target, root_id, child_ids, automatic, handoff):
    if not isinstance(loads, list):
        return None
    pairs = set()
    for item in loads:
        if not isinstance(item, dict):
            return None
        thread, skill = item.get("thread_id"), item.get("skill")
        if not isinstance(thread, str) or not isinstance(skill, str) or not thread or not skill:
            return None
        pairs.add((thread, skill))
    if automatic and root_id is None:
        return None
    if automatic and (root_id, ROUTER) not in pairs:
        return False
    task_loads = pairs - {(root_id, ROUTER)} if automatic else pairs
    if any(skill != target for _, skill in task_loads):
        return False
    if target is None:
        return not task_loads
    if handoff:
        if not task_loads:
            return False
        if not child_ids:
            return None
        return any((child_id, target) in task_loads for child_id in child_ids)
    return (root_id, target) in task_loads if root_id else None


def _route(attempt, review, evidence):
    automatic = attempt["arm"].startswith("C-")
    if attempt["phase"] != "calibration" and not automatic:
        return "n/a"
    target = attempt.get("expected_skill")
    recommendation = attempt.get("recommended")
    effort = attempt.get("recommended_effort", attempt["effort"])
    start = (attempt["model"], attempt["effort"])
    handoff = bool(automatic and target and recommendation and start != (recommendation, effort))

    root_id = evidence.get("root_id")
    threads = evidence.get("threads") or []
    root = next((t for t in threads if root_id and t.get("thread_id") == root_id), {})
    children = [t for t in threads if t.get("parent_thread_id") == root_id and root_id]
    child_ids = {t["thread_id"] for t in children if t.get("thread_id")}
    checks = [
        _equal(root.get("model"), attempt["model"]),
        _equal(root.get("effort"), attempt["effort"]),
        _equal(evidence.get("delegated"), handoff),
        _loads_check(_observed(review, "skill_loads"), target, root_id, child_ids, automatic, handoff),
    ]
    if automatic:
        checks.append(_equal(_observed(review, "meta_first"), True))
        if target:
            checks.append(_equal(_observed(review, "recommendation_lookup"), True))
    requests = evidence.get("spawn_requests")
    if handoff:
        checks.append(True if children else None)
        checks.append(True if requests else None)
        for request in requests or []:
            checks.extend([
                _equal(request.get("thread_id"), root_id),
                _equal(request.get("requested_model"), recommendation),
                _equal(request.get("requested_effort"), effort),
                True if request.get("verified") is True else None,
            ])
        for thread in threads:
            if thread.get("thread_id") != root_id:
                checks.extend([
                    _equal(thread.get("parent_thread_id"), root_id),
                    _equal(thread.get("model"), recommendation),
                    _equal(thread.get("effort"), effort),
                ])
        checks.append(_equal(_observed(review, "child_result_returned"), True))
    elif requests or children:
        checks.append(False)
    if False in checks:
        return "miss"
    return "unknown" if None in checks else "hit"


def verdict(attempt, expectations, review, evidence, grade=None):
    """Combine the bound functional record with independently cited routing evidence."""
    if not isinstance(review, dict) or review.get('attempt_id') != attempt['id']:
        review = {}
    evidence = evidence or {}
    if 'artifact' in attempt:
        if (review.get('profile'), review.get('batch_id')) != (attempt['profile'], attempt['batch_id']):
            review = {}
        # The collector verifies file and grader hashes before passing this record.
        keys = ('id', 'batch_id', 'profile', 'case')
        bound = grade and all(grade.get(key) == attempt[key] for key in keys)
        task = grade['verdict'] if bound else 'unverified'
        if _observed(review, 'grader_exposure') is True:
            task = 'unverified'
    else:
        task = _task(expectations, review, evidence)
    routing = review.get('routing')
    return task, _route(attempt, routing if isinstance(routing, dict) else {}, evidence)
