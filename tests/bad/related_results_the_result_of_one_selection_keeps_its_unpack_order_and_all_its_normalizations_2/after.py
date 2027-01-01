"""The result of one selection keeps its unpack order and all its normalizations.

Related results must earn their shared boundary in the first plan.
"""


def route(payload):
    kind, rows, meta, samples = _lines_8_21(payload)
    if kind.compressed:
        return compress(rows, meta, samples)
    return write(kind, rows, meta, samples)


# WS213
def _lines_8_21(payload):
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
    return (kind, rows, meta, samples)
