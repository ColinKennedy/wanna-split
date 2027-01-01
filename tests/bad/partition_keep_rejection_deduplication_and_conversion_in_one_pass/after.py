"""Keep rejection deduplication and conversion in one pass.

A classifier reports rejects to the caller and returns the accepted records.

``Was`` compares with ``import_scans`` in
good/partition_both_paths_must_process_the_current_item_and_only_update_their_own_collections.py.
"""


# Now: continue
def import_scans(scans, station):
    skipped = []
    station = station or choose_station()
    readings = _lines_14_29(scans, skipped, station)

    rows = summarize(readings)
    return Report(rows=rows, skipped=skipped)


# WS209
def _lines_14_29(scans, skipped, station):
    readings = []
    if METRIC:
        units = metric_units()
    else:
        units = {}
    known = set()
    for scan in scans:
        if not supported(scan):
            skipped.append(Problem(scan))
            continue
        record = decode(scan, units)
        if record.key in known:
            continue
        known.add(record.key)
        reading = convert(record, station)
        readings.append((record, reading))
    return readings
