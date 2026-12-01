def merge_windows(windows):
    ordered = iter(sorted(windows))
    first = next(ordered, None)
    if first is None:
        return []
    start, end = first
    merged = []
    for left, right in ordered:
        if left > end:
            merged.append([start, end])
            start, end = left, right
        else:
            end = max(end, right)
    return merged + [[start, end]]
