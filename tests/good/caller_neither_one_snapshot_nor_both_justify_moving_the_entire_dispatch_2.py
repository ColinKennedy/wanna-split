"""Neither one snapshot nor both justify moving the entire dispatch.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``send`` in
good/caller_neither_one_snapshot_nor_both_justify_moving_the_entire_dispatch.py.
"""


# Was: local = list(LOCAL)
# Was: remote = list(REMOTE)
# Now: local = tuple(LOCAL)
# Now: remote = set(REMOTE)
def send(events):
    'Keep the original subscriptions for this batch.'
    local = tuple(LOCAL)
    remote = set(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
