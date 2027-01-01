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


# Was: local = list(LOCAL)
# Was: remote = list(REMOTE)
# Now: local = tuple(LOCAL)
# Now: remote = set(REMOTE)
def send_2(events):
    'Keep the original subscriptions for this batch.'
    local = tuple(LOCAL)
    remote = set(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)


# Was: local = list(LOCAL)
# Now: local = LOCAL
def send_3(events):
    'Keep the original subscriptions for this batch.'
    local = LOCAL
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
