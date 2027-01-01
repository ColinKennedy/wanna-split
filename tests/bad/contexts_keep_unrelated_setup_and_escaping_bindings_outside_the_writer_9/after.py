"""Keep unrelated setup and escaping bindings outside the writer.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``dispatch`` in
bad/contexts_a_checked_endpoint_replaces_the_input_only_after_every_send.
"""


# Was: target = locate(root, batch)
# Now: with guard():
# Now: target = locate(root, batch)
def dispatch(root, batches):
    for batch in batches:
        with guard():
            target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            _lines_21_24(endpoints)
            target = endpoints[-1]
        confirm(target)


# WS208
def _lines_21_24(endpoints):
    payload = build_packet()
    for endpoint in endpoints:
        with connection(endpoint) as stream:
            stream.send(payload)
