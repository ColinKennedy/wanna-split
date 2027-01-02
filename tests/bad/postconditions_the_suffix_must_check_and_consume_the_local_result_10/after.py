"""The suffix must check and consume the local result.

A required result of a scan can own its failure path.

``Was`` compares with ``load`` in
bad/postconditions_checked_derivations_finish_the_fallback_within_its_exception_boundary.
"""


# Was: def load(zone):
# Now: def load(zone, len):
def load_10(zone, len):
    label = _lines_13_32(len, zone)
    return publish(label)


# WS201
def _lines_13_32(len, zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label
