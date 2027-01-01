"""Keep unrelated setup and escaping bindings outside the writer.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``dispatch`` in
bad/contexts_a_checked_endpoint_replaces_the_input_only_after_every_send.
"""


# Was: endpoints = [resolve(target, key) for key in batch.channels]
# Now: endpoints = [resolve(root, key) for key in batch.channels]
def dispatch(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(root, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)


# Was: if not ready(endpoints[-1]):
# Now: if not ready(endpoints[0]):
def dispatch_2(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[0]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)


# Was: activate(endpoints[-1])
# Now: activate(batch)
def dispatch_3(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(batch)
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)


def dispatch_4(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[batch.index]):
                activate(endpoints[batch.index])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[batch.index]
        confirm(target)


# Was: for endpoint in endpoints:
# Now: for endpoint in batch.channels:
def dispatch_5(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in batch.channels:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)


# Was: target = endpoints[-1]
# Now: target = endpoints[0]
def dispatch_6(root, batches):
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
            target = endpoints[0]
        confirm(target)


# Was: target = endpoints[-1]
# Now: target = batch.channels[-1]
def dispatch_7(root, batches):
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
            target = batch.channels[-1]
        confirm(target)


# Was: confirm(target)
# Now: confirm(target, endpoints)
def dispatch_8(root, batches):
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
        confirm(target, endpoints)


# Was: target = locate(root, batch)
# Now: with guard():
# Now: target = locate(root, batch)
def dispatch_9(root, batches):
    for batch in batches:
        with guard():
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
        confirm(target)
