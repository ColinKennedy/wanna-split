"""The result of one selection keeps its unpack order and all its normalizations.

Related results must earn their shared boundary in the first plan.
"""


def route(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(rows)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = frozenset(flags)
    if kind.compressed:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)


def route_2(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    packet = (tuple(packet) + (None,) * 4)[:4]
    kind, rows, meta, samples = packet
    rows = tuple(rows)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if kind.compressed:
        return compress(rows, meta, samples)
    return write(kind, rows, meta, samples)
