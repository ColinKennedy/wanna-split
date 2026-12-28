def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _collect_alert_lines(batch, config)
    if not lines:
        return 0
    _send_in_chunks(endpoint, lines, config, send)
    return len(lines)


def _resolve_endpoint(batch, config):
    target = batch["target"].strip().lower()
    channel = config["aliases"].get(target, target)
    return config["destinations"][channel]


def _collect_alert_lines(batch, config):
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


def _send_in_chunks(endpoint, lines, config, send):
    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
