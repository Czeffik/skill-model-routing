def latest_status(events):
    return {item: status for item, _, status in sorted(events, key=lambda event: event[1])}
