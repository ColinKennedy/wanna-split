"""An incomplete or different flush cannot hide the counter.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``collect`` in
bad/related_results_a_final_flush_returns_the_observation_already_made_for_the_error.
"""


# Was: events.append(device.decode(channel))
# Now: events.append(device.decode(channel.pop()))
def collect(device, channel):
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
