"""Unrelated results or cross field updates are not a normalized record.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``route`` in
bad/related_results_the_result_of_one_selection_keeps_its_unpack_order_and_all_its_normalizations.
"""


# Was: rows = tuple(rows)
# Now: rows = tuple(samples)
def route(payload):
    packet = _lines_13_19(payload)
    return _lines_20_31(packet)


# WS201
def _lines_13_19(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_20_31(packet):
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(samples)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = frozenset(flags)
    if kind.compressed:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)
