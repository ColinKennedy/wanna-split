"""An incomplete or different flush cannot hide the counter.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``collect`` in
bad/related_results_a_final_flush_returns_the_observation_already_made_for_the_error.
"""


# Was: sample = device.read(pending)
# Now: sample = device.read(0)
def collect(device, channel):
    events = []
    pending = 0
    sample = device.read(0)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: device.consume(pending)
# Now: device.consume(1)
def collect_2(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(1)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: if pending:
# Now: if channel:
def collect_3(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if channel:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: if sample.tagged:
# Now: if device.active:
def collect_4(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if device.active:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: while sample is not None:
# Now: while sample is not None and channel.pop():
def collect_5(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None and channel.pop():
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: if sample.tagged:
# Now: if sample.tagged and channel.flags.pop():
def collect_6(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged and channel.flags.pop():
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: events.append(device.decode(channel))
# Now: events.append(device.decode(channel.pop()))
def collect_7(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel.pop()))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: pending += 1
# Now: pending = 1
def collect_8(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending = 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: events = []
# Now: events = device.events
def collect_9(device, channel):
    events = device.events
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# Was: pending = 0
# Now: device.notify()
def collect_10(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        device.notify()
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)
