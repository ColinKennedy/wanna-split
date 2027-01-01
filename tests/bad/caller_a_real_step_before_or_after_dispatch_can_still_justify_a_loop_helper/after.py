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
    _lines_15_21(events, local)


# WS208
def _lines_15_21(events, local):
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
