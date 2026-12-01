def apply_overrides(base, changes):
    kept = {key: value for key, value in base.items() if key not in changes}
    return {**kept, **{key: value for key, value in changes.items() if value is not None}}
