"""A single delivery call does not justify moving the entire report.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``announce`` in
good/caller_a_single_delivery_call_does_not_justify_moving_the_entire_report.py.
"""


# Was: channel.out.send(' | '.join(labels))
# Now: channel.write(tuple(labels))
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
    channel.write(tuple(labels))
