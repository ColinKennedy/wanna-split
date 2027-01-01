"""A real step before or after dispatch can still justify a loop helper.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``send`` in
good/caller_neither_one_snapshot_nor_both_justify_moving_the_entire_dispatch.py.
"""


# Was: local = list(LOCAL)
# Now: local = collect_local(LOCAL)
def send(events):
    'Keep the original subscriptions for this batch.'
    local = collect_local(LOCAL)
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)


# Was: local = list(LOCAL)
# Now: local = list(select(LOCAL))
def send_2(events):
    'Keep the original subscriptions for this batch.'
    local = list(select(LOCAL))
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)


# Now: start_batch()
def send_3(events):
    'Keep the original subscriptions for this batch.'
    start_batch()
    local = list(LOCAL)
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)


# Now: commit_batch()
def send_4(events):
    'Keep the original subscriptions for this batch.'
    local = list(LOCAL)
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
    commit_batch()
