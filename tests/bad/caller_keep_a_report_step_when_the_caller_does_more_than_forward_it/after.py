"""Keep a report step when the caller does more than forward it.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``announce`` in
good/caller_a_single_delivery_call_does_not_justify_moving_the_entire_report.py.
"""


# Was: channel.out.send(' | '.join(labels))
# Now: channel.out.send(labels, timestamp())
def announce(events, channel):
    'Report the available events.'
    labels = _lines_14_20(events)
    if not labels:
        labels.append('empty')
    channel.out.send(labels, timestamp())


# WS201
def _lines_14_20(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


# Was: channel.out.send(' | '.join(labels))
# Now: channel.out.send(labels, style=mode)
def announce_2(events, channel):
    'Report the available events.'
    labels = _lines_30_36(events)
    if not labels:
        labels.append('empty')
    channel.out.send(labels, style=mode)


# WS201
def _lines_30_36(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


# Was: channel.out.send(' | '.join(labels))
# Now: channel.out.send(separator.join(labels))
def announce_3(events, channel):
    'Report the available events.'
    labels = _lines_46_52(events)
    if not labels:
        labels.append('empty')
    channel.out.send(separator.join(labels))


# WS201
def _lines_46_52(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


# Was: channel.out.send(' | '.join(labels))
# Now: channel.out.send([label for label in labels if visible(label)])
def announce_4(events, channel):
    'Report the available events.'
    labels = _lines_62_68(events)
    if not labels:
        labels.append('empty')
    channel.out.send([label for label in labels if visible(label)])


# WS201
def _lines_62_68(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


# Was: channel.out.send(' | '.join(labels))
# Now: channel.pick().send(labels)
def announce_5(events, channel):
    'Report the available events.'
    labels = _lines_78_84(events)
    if not labels:
        labels.append('empty')
    channel.pick().send(labels)


# WS201
def _lines_78_84(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


# Was: channel.out.send(' | '.join(labels))
# Now: channel.out.send(labels)
# Now: channel.flush()
def announce_6(events, channel):
    'Report the available events.'
    labels = _lines_95_101(events)
    if not labels:
        labels.append('empty')
    channel.out.send(labels)
    channel.flush()


# WS201
def _lines_95_101(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels


def announce_7(events, channel):
    'Report the available events.'
    labels = _lines_110_116(events)
    if not labels:
        labels.append('empty')
    channel.events = {event: tag for event, tag in channel.events.items() if tag in labels}


# WS201
def _lines_110_116(events):
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    return labels
