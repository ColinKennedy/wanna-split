# Alerts · alerts1

[Source](../cases/alerts/source.py)

## Unaided

Editor `claude-haiku-5-5`

```python
def _resolve_endpoint(batch, config):
    target = batch["target"].strip().lower()
    channel = config["aliases"].get(target, target)
    return config["destinations"][channel]


def _format_event_lines(events, config):
    seen_ids = set()
    lines = []
    for event in events:
        if event["level"] < config["threshold"]:
            continue
        event_id = event["id"]
        if event_id in seen_ids:
            continue
        seen_ids.add(event_id)
        title = event["title"].strip()
        lines.append(f"{event_id}: {title}")
    return lines


def _send_in_chunks(lines, limit, endpoint, send):
    for start in range(0, len(lines), limit):
        chunk = lines[start:start + limit]
        send(endpoint, "\n".join(chunk))


def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _format_event_lines(batch["events"], config)
    if not lines:
        return 0
    _send_in_chunks(lines, config["limit"], endpoint, send)
    return len(lines)
```

## Deep · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
Indented ranges are optional helpers inside the parent. Extract innermost first.
send_alerts
Plan 1
Lines 2-7: (batch, config) -> endpoint
  Keep internal: aliases, channel, cleaned, destinations, raw
  Lines 2-5: (batch, config) -> channel
    Keep internal: aliases, cleaned, raw
Lines 9-19: (batch, config) -> lines
  Keep internal: event, key, seen, title
```

```python
def _resolve_channel(batch, config):
    raw = batch["target"]
    cleaned = raw.strip().lower()
    aliases = config["aliases"]
    return aliases.get(cleaned, cleaned)


def _resolve_endpoint(batch, config):
    channel = _resolve_channel(batch, config)
    destinations = config["destinations"]
    return destinations[channel]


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
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both entry points read clearly and keep the same order: resolve the endpoint, collect filtered and deduplicated lines, return 0 if there are none, then send in chunks. The threshold and first-occurrence-per-id rules are equally easy to find, in `_collect_alert_lines` (A) and `_format_event_lines` (B). A splits endpoint lookup into `_resolve_endpoint`, which calls `_resolve_channel`, so following the three-line rule of normalizing, applying the alias and looking up the destination takes an extra hop and re-passes `batch` and `config`, with intermediate names (`raw`, `cleaned`) that add little. B keeps that rule together in one small `_resolve_endpoint`. B also names the delivery step `_send_in_chunks`, with `lines`, `limit`, `endpoint` and `send` passed explicitly, so the entry point reads as a summary and a batching change has an obvious home. A's inline chunk loop is also clear, so B's advantage is modest and comes mainly from avoiding A's nested resolver. B's `_format_event_lines` name somewhat understates that it also filters and deduplicates, which A's `_collect_alert_lines` conveys better.

Risk reported by the judge — none

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

Both entry points show the same order: resolve the endpoint, build the filtered and deduplicated lines, return 0 if there are none, then send in chunks. In each, the threshold and first-eligible-ID dedup rules sit in one clearly named helper (`_format_event_lines` in A, `_collect_alert_lines` in B). A resolves the target in one short `_resolve_endpoint` function, where normalization, alias fallback and destination lookup read together. B splits this into `_resolve_endpoint` and `_resolve_channel`, with single-use locals such as `raw`, `aliases` and `destinations`, so changing alias precedence means following an extra call for little gain. A also has clearer names (`seen_ids`, `event_id`), and `_format_event_lines` takes `events` directly. B keeps the chunking loop inline, which is easy to read and arguably avoids A's small navigation step into `_send_in_chunks`. A's helper has a clear name and interface, though, and B's extra resolution layer costs more than that.

Risk reported by the judge — none

## Caller · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
send_alerts
Plan 1
Lines 2-7: (batch, config) -> endpoint
  Keep internal: aliases, channel, cleaned, destinations, raw
Lines 9-19: (batch, config) -> lines
  Keep internal: event, key, seen, title
```

```python
def _resolve_endpoint(batch, config):
    raw = batch["target"]
    cleaned = raw.strip().lower()
    aliases = config["aliases"]
    channel = aliases.get(cleaned, cleaned)
    destinations = config["destinations"]
    return destinations[channel]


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
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

Both resolve the endpoint first, then filter by threshold, deduplicate by ID, format the lines and send them in chunks. In A, the entry point reads as those stages plus a visible empty-result return. Its `_resolve_endpoint` is compact without becoming cryptic, `seen_ids` and `event_id` are clearer than B's `seen` and `key`, and `_format_event_lines` takes only the events and config. The threshold and deduplication rules are easy to find and change there. B's inline chunk loop is a real advantage, since it shows the send side effect directly and avoids A's four-argument `_send_in_chunks` helper. B's `_resolve_endpoint`, however, spreads a simple lookup across `raw`, `cleaned`, `aliases` and `destinations`, and `_collect_alert_lines` takes the whole batch only to read its events. A is modestly easier to read and change.

Risk reported by the judge — Neither rewrite appears to change behavior from the original.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both resolve the endpoint and then filter, deduplicate and format events the same way, so each has the threshold and first-qualifying-ID rules in one collection helper. B's entry point reads more clearly as resolve, format, return early if empty, send, count. `_send_in_chunks` has a self-explanatory interface that lets a reader skip the slicing and joining, while A leaves that loop inline in `send_alerts`, mixing chunking mechanics with the top-level flow. B also passes `batch["events"]` explicitly and uses clearer names (`seen_ids`, `event_id`) than A's `seen` and `key`, and its `_resolve_endpoint` drops A's low-value intermediates. The costs are one more helper to open to change chunk formatting, and a name, `_format_event_lines`, that understates that it also applies the `config["threshold"]` filter and deduplication. A's `_collect_alert_lines` describes that job somewhat better, but this does not outweigh B's clearer flow.

Risk reported by the judge — none

## Ranges · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
send_alerts
Plan 1
Lines 2-7: (batch, config) -> endpoint
Lines 9-19: (batch, config) -> lines
```

```python
def _resolve_endpoint(batch, config):
    cleaned = batch["target"].strip().lower()
    channel = config["aliases"].get(cleaned, cleaned)
    return config["destinations"][channel]


def _collect_lines(batch, config):
    seen = set()
    lines = []
    for event in batch["events"]:
        if event["level"] < config["threshold"]:
            continue
        key = event["id"]
        if key in seen:
            continue
        seen.add(key)
        lines.append(f"{key}: {event['title'].strip()}")
    return lines


def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _collect_lines(batch, config)

    if not lines:
        return 0

    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start:start + limit]
        send(endpoint, "\n".join(chunk))
    return len(lines)
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both entry points show the same order: resolve the endpoint, build the lines, return 0 if there are none, send in chunks, return the count. Both keep the threshold and first-seen ID deduplication rules in one collection helper, so a maintainer would change the threshold comparison (`event["level"] < config["threshold"]`) in `_collect_lines` in A or `_format_event_lines` in B. B is modestly easier to follow. `event_id`, `seen_ids` and the separate `title` step state intent better than A's `key`, `seen` and inline formatting. `_format_event_lines` also takes `events` explicitly and says it produces formatted lines. B's `_send_in_chunks` has a clear name that lets the reader skip the slicing and joining, while still showing at the call site that sending happens. A's inline chunk loop is also clear and avoids one jump with four arguments, so B's advantage is small.

Risk reported by the judge — none

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

The two are very close. In both, the entry point shows endpoint resolution, line building, the early `return 0` and the returned line count, and `_resolve_endpoint` is effectively identical. The threshold rule and the first-occurrence de-duplication by ID, applied after the threshold check, sit in `_format_event_lines` in A and `_collect_lines` in B. Neither name signals that filtering and de-duplication happen there. A is slightly easier to follow inside that helper: `seen_ids`, `event_id` and a separate `title` variable state intent better than B's `seen`, `key` and inline `event['title'].strip()`. A also passes only `events` and `config`, and `send_alerts` reads as a short sequence of steps. B keeps the chunked sending inline, so newline joining and the `send` side effect are visible at the entry point without another jump, which is a real advantage. A's `_send_in_chunks` takes four arguments for a three-line loop, but its name and interface are clear enough to skip its body, and changes to batching or message assembly have an obvious home.

Risk reported by the judge — No behavioral difference between A, B and the original is apparent. All share some inherited edge cases: a negative `limit` sends nothing but still returns the line count, a zero `limit` raises only when there are lines to send, and a `send` failure partway through leaves earlier chunks already delivered.
