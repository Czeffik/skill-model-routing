def pack_batches(sizes, limit):
    groups = []
    total = 0
    for size in sorted(sizes):
        if not groups or total + size > limit:
            groups.append([])
            total = 0
        groups[-1].append(size)
        total += size
    return groups
