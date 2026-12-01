def latest_status(events):
    latest = {}
    for item, number, status in events:
        if item not in latest or number >= latest[item][0]:
            latest[item] = (number, status)
    return {item: record[1] for item, record in latest.items()}
