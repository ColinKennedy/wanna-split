"""A single delivery call does not justify moving the entire report.

A useful helper leaves another meaningful step in its caller.
"""


def announce(events, channel):
    'Report the available events.'
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    if not labels:
        labels.append('empty')
    channel.out.send(' | '.join(labels))


# Was: channel.out.send(' | '.join(labels))
# Now: deliver(labels)
def announce_2(events, channel):
    'Report the available events.'
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    if not labels:
        labels.append('empty')
    deliver(labels)


# Was: channel.out.send(' | '.join(labels))
# Now: channel.write(tuple(labels))
def announce_3(events, channel):
    'Report the available events.'
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    if not labels:
        labels.append('empty')
    channel.write(tuple(labels))
