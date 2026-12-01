"""Grade a neutral control from its entire delivered answer."""

import json
import re


def grade(submitted, case):
    expected = case['expected_answer']
    try:
        answer = submitted.read_text(encoding='utf-8').strip()
        if type(expected) is int:
            actual = int(answer) if re.fullmatch(r'[+-]?[0-9]+', answer) else None
        else:
            actual = json.loads(answer)
    except (UnicodeError, ValueError):
        actual = None
    ok = type(actual) is type(expected) and actual == expected
    return dict(verdict='pass' if ok else 'fail', reason='Parsed complete response' if ok else 'Wrong answer or format',
                checks=[dict(id='exact-answer', status='pass' if ok else 'fail')], expected=expected)
