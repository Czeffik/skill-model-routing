def latest_status(events):
    return {item: status for item, _, status in events}
