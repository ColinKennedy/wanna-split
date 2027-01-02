"""Keep unrelated setup and escaping bindings outside the writer.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``dispatch`` in
bad/contexts_a_checked_endpoint_replaces_the_input_only_after_every_send.
"""


def dispatch(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[batch.index]):
                activate(endpoints[batch.index])
            _lines_17_20(endpoints)
            target = endpoints[batch.index]
        confirm(target)


# WS208
def _lines_17_20(endpoints):
    payload = build_packet()
    for endpoint in endpoints:
        with connection(endpoint) as stream:
            stream.send(payload)
