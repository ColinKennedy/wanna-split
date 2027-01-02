"""A delivery call can finish an earlier workflow.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``announce`` in
good/caller_a_single_delivery_call_does_not_justify_moving_the_entire_report.py.
"""


# Was: 'Report the available events.'
# Now: channel.prepare(events)
def announce(events, channel):
    channel.prepare(events)
    labels = _lines_14_20(events)
    if not labels:
        labels.append('empty')
    channel.out.send(' | '.join(labels))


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
