"""Preserve the context barrier for unrelated or escaping work.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``record`` in
bad/mutation_keep_the_independent_completion_check_in_the_protected_update.
"""


# Was: samples.append(Reading(now, change))
# Now: samples.append(Reading(now, change, meter.clear()))
def record(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change, meter.clear()))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()
