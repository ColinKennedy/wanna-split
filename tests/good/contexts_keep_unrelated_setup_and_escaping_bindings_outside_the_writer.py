"""Keep unrelated setup and escaping bindings outside the writer.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``dispatch`` in
bad/contexts_a_checked_endpoint_replaces_the_input_only_after_every_send.
"""


# Was: payload = build_packet()
# Now: payload = endpoints.pop()
def dispatch(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = endpoints.pop()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)


# Was: confirm(target)
# Now: confirm(target, stream)
def dispatch_2(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target, stream)


# Now: record(endpoint)
def dispatch_3(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
                    record(endpoint)
            target = endpoints[-1]
        confirm(target)
