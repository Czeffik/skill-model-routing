def expand_counts(runs):
    totals = {}
    for label, count in runs:
        totals[label] = totals.get(label, 0) + count
    return [label for label, count in totals.items() for _ in range(count)]
