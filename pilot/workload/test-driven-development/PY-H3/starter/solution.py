def expand_counts(runs):
    result = []
    for label, count in dict(runs).items():
        result.extend([label] * count)
    return result
