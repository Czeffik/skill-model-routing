def pack_batches(sizes, limit):
    packed = []
    group = []
    remaining = limit
    for size in sizes:
        if size > remaining:
            packed.append(group)
            group = []
            remaining = limit
        group.append(size)
        remaining -= size
    if group:
        packed.append(group)
    return packed
