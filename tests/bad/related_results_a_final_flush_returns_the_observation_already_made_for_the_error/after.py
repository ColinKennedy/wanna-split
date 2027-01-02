"""A final flush returns the observation already made for the error.

Related results must earn their shared boundary in the first plan.
"""


def collect(device, channel):
    events, sample = _lines_8_23(channel, device)
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)


# WS209, changes device
def _lines_8_23(channel, device):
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
        pending = 0
    return (events, sample)
