from bisect import bisect_right


def next_page(ids, after, limit):
    start = 0 if after is None else bisect_right(ids, after)
    return ids[start:start + limit]
