"""Neither one snapshot nor both justify moving the entire dispatch.

A useful helper leaves another meaningful step in its caller.
"""


def send(events):
    'Keep the original subscriptions for this batch.'
    local = list(LOCAL)
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
