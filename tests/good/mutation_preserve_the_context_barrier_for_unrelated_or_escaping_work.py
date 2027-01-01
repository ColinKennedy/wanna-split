"""Preserve the context barrier for unrelated or escaping work.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``record`` in
bad/mutation_keep_the_independent_completion_check_in_the_protected_update.
"""


# Was: drop = samples.popleft
# Now: drop = stream.other.popleft
def record(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = stream.other.popleft
        while samples and samples[0].instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: now = meter.read()
# Now: now = meter.pop()
def record_2(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.pop()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: samples.append(Reading(now, change))
# Now: meter.samples.append(Reading(now, change))
def record_3(meter, key, change):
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
            meter.samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: stream.done = stream.elapsed
# Now: meter.done = stream.elapsed
def record_4(meter, key, change):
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
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            meter.done = stream.elapsed
    meter.notify()


# Was: stream.done = stream.elapsed
# Now: stream.other = stream.elapsed
def record_5(meter, key, change):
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
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.other = stream.elapsed
    meter.notify()


# Was: if stream.count >= stream.goal and stream.done is None:
# Now: if meter.count >= stream.goal and stream.done is None:
def record_6(meter, key, change):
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
            samples.append(Reading(now, change))
        if meter.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: if stream.count >= stream.goal and stream.done is None:
# Now: if publish() and stream.count >= stream.goal and stream.done is None:
def record_7(meter, key, change):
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
            samples.append(Reading(now, change))
        if publish() and stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: while samples and samples[0].instant < limit:
# Now: while samples and meter.instant < limit:
def record_8(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and meter.instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: while samples and samples[0].instant < limit:
# Now: while samples and samples.pop().instant < limit:
def record_9(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples.pop().instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: if change > 0:
# Now: if change > 0 and meter.reset():
def record_10(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            drop()
        if change > 0 and meter.reset():
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: stream.done = stream.elapsed
# Now: stream.done = meter.elapsed
def record_11(meter, key, change):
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
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = meter.elapsed
    meter.notify()


# Was: meter.notify()
# Now: meter.notify(now)
def record_12(meter, key, change):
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
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify(now)


# Now: publish()
def record_13(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            drop()
            publish()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: samples.append(Reading(now, change))
# Now: samples.append(Reading(now, key))
def record_14(meter, key, change):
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
            samples.append(Reading(now, key))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()


# Was: samples.append(Reading(now, change))
# Now: samples.append(Reading(now, change, meter.clear()))
def record_15(meter, key, change):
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


# Was: stream = meter.by_key[key]
# Was: stream.count += change
# Now: if key:
# Now: stream = meter.by_key[key]
def record_16(meter, key, change):
    with meter.guard:
        if key:
            stream = meter.by_key[key]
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
    meter.notify()


# Was: drop()
# Now: with extra():
# Now: drop()
def record_17(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            with extra():
                drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()
