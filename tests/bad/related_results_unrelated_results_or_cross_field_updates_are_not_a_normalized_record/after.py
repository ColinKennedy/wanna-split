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


# Was: rows = tuple(rows)
# Now: rows = tuple(samples)
def route_2(payload):
    packet = _lines_39_45(payload)
    return _lines_46_57(packet)


# WS201
def _lines_39_45(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_46_57(packet):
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


# Was: if meta is None:
# Now: if rows is None:
def route_3(payload):
    packet = _lines_63_69(payload)
    return _lines_70_81(packet)


# WS201
def _lines_63_69(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_70_81(packet):
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(rows)
    if rows is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = frozenset(flags)
    if kind.compressed:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)


# Was: flags = frozenset(flags)
# Now: flags = get_flags()
def route_4(payload):
    packet = _lines_87_93(payload)
    return _lines_94_105(packet)


# WS201
def _lines_87_93(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_94_105(packet):
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(rows)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = get_flags()
    if kind.compressed:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)


# Was: if kind.compressed:
# Now: if rows:
def route_5(payload):
    packet = _lines_111_117(payload)
    return _lines_118_129(packet)


# WS201
def _lines_111_117(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_118_129(packet):
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(rows)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = frozenset(flags)
    if rows:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)


# Now: audit(payload)
def route_6(payload):
    packet = _lines_134_141(payload)
    return _lines_142_153(packet)


# WS201
def _lines_134_141(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        audit(payload)
        packet = payload.read()
    else:
        raise BadPacket(payload)
    return packet


# WS205
def _lines_142_153(packet):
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
