"""Unrelated results or cross field updates are not a normalized record.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``route`` in
bad/related_results_the_result_of_one_selection_keeps_its_unpack_order_and_all_its_normalizations.
"""


# Was: kind, rows, meta, samples, flags = packet
# Now: kind, rows, meta, samples = packet
# Now: flags = options()
def route(payload):
    packet = _lines_14_20(payload)
    return _lines_21_33(packet)


# WS201
def _lines_14_20(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_21_33(packet):
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples = packet
    flags = options()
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
