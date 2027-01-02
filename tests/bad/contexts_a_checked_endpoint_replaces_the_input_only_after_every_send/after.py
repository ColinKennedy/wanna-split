"""A checked endpoint replaces the input only after every send.

A manager may suppress an exception even when its name gives no hint.
"""


def dispatch(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            target = _lines_11_18(batch, target)
        confirm(target)


# WS201
def _lines_11_18(batch, target):
    endpoints = [resolve(target, key) for key in batch.channels]
    if not ready(endpoints[-1]):
        activate(endpoints[-1])
    payload = build_packet()
    for endpoint in endpoints:
        with connection(endpoint) as stream:
            stream.send(payload)
    target = endpoints[-1]
    return target
