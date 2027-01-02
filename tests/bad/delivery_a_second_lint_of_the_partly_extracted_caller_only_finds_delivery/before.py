"""A second lint of the partly extracted caller only finds delivery.

Check the boundary between preparing records and dispatching batches.
"""


def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _collect_alert_lines(batch, config)

    if not lines:
        return 0

    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
    return len(lines)
