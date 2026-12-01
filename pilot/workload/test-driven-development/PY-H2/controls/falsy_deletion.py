def apply_overrides(base, changes):
    result = base.copy()
    for key, value in changes.items():
        if not value:
            result.pop(key, None)
        else:
            result[key] = value
    return result
