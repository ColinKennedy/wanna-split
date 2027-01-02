"""Alerts keep the empty guard and count in the caller.

Check the boundary between preparing records and dispatching batches.
"""


def send_alerts(batch, config, send):
    endpoint = _lines_8_13(batch, config)

    lines = _lines_15_25(batch, config)

    if not lines:
        return 0
    _lines_29_32(config, endpoint, lines, send)
    return len(lines)


# WS201
def _lines_8_11(batch, config):
    raw = batch["target"]
    cleaned = raw.strip().lower()
    aliases = config["aliases"]
    channel = aliases.get(cleaned, cleaned)
    return channel


# WS201
def _lines_8_13(batch, config):
    channel = _lines_8_11(batch, config)
    destinations = config["destinations"]
    endpoint = destinations[channel]
    return endpoint


# WS201
def _lines_15_25(batch, config):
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
    return lines


# WS208
def _lines_29_32(config, endpoint, lines, send):
    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
