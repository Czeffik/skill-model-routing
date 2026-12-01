def next_page(ids, after, limit):
    return [item for item in ids if after is None or item >= after][:limit]
