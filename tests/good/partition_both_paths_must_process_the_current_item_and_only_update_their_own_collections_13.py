"""Both paths must process the current item and only update their own collections.

A classifier reports rejects to the caller and returns the accepted records.

``Was`` compares with ``import_scans`` in
good/partition_both_paths_must_process_the_current_item_and_only_update_their_own_collections.py.
"""


# Was: reading = convert(record, station)
# Now: continue
# Now: reading = convert(record, skipped)
def import_scans(scans, station):
    skipped = []
    station = station or choose_station()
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
        reading = convert(record, skipped)
        readings.append((record, reading))

    rows = summarize(readings)
    return Report(rows=rows, skipped=skipped)
