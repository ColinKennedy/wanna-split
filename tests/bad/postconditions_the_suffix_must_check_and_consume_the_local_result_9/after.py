"""The suffix must check and consume the local result.

A required result of a scan can own its failure path.

``Was`` compares with ``load`` in
bad/postconditions_checked_derivations_finish_the_fallback_within_its_exception_boundary.
"""


# Was: return publish(label)
# Now: return publish(label, sources)
def load(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = _lines_17_21(zone)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = _lines_26_28(records)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return publish(label, sources)


# WS201
def _lines_17_21(zone):
    records = set()
    for sensor in discover(zone):
        reading = read(sensor)
        if reading.valid:
            records.add(reading)
    return records


# WS202
def _lines_26_28(records):
    sources = {row.source for row in records}
    if len(sources) != 1:
        raise Ambiguous(sources)
    return sources
