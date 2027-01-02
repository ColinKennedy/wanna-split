"""Direct removal needs neither an alias nor a final transition.

Mutations belong to one operation only when its inputs and effects stay
visible.
"""


def record(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        _lines_12_18(change, meter, stream)
    meter.notify()


# WS209, changes stream
def _lines_12_18(change, meter, stream):
    now = meter.read()
    limit = now - meter.window
    samples = stream.samples
    while samples and samples[0].instant < limit:
        samples.popleft()
    if change > 0:
        samples.append(Reading(now, change))
