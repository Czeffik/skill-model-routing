from bisect import bisect_left


def next_page(ids, after, limit):
    start = 0 if after is None else bisect_left(ids, after)
    return ids[start:start + limit]
