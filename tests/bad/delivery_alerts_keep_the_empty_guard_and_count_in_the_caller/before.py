"""Alerts keep the empty guard and count in the caller.

Check the boundary between preparing records and dispatching batches.
"""


def send_alerts(batch, config, send):
    raw = batch["target"]
    cleaned = raw.strip().lower()
    aliases = config["aliases"]
    channel = aliases.get(cleaned, cleaned)
    destinations = config["destinations"]
    endpoint = destinations[channel]

    seen = set()
    lines = []
    for event in batch["events"]:
        if event["level"] < config["threshold"]:
            continue
        key = event["id"]
        if key in seen:
            continue
        seen.add(key)
        title = event["title"].strip()
        lines.append(f"{key}: {title}")

    if not lines:
        return 0
    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
    return len(lines)
