def expand_counts(runs):
    result = []
    for label, count in runs:
        result.extend([label] * count)
    return result
