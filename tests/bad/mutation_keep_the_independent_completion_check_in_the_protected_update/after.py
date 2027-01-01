"""Keep the independent completion check in the protected update.

Mutations belong to one operation only when its inputs and effects stay
visible.
"""


def record(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        _lines_12_21(change, meter, stream)
    meter.notify()


# WS209, changes stream
def _lines_12_21(change, meter, stream):
    now = meter.read()
    limit = now - meter.window
    samples = stream.samples
    drop = samples.popleft
    while samples and samples[0].instant < limit:
        drop()
    if change > 0:
        samples.append(Reading(now, change))
    if stream.count >= stream.goal and stream.done is None:
        stream.done = stream.elapsed
