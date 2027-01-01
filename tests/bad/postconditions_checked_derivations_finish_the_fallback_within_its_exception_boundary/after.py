"""Checked derivations finish the fallback within its exception boundary.

A required result of a scan can own its failure path.
"""


def load(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            label = _lines_12_25(zone)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return publish(label)


# WS201
def _lines_12_25(zone):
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
    return label
