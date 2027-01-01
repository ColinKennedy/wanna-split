"""A skip can filter the decoded record without a set.

A classifier reports rejects to the caller and returns the accepted records.
"""


def import_scans(scans, station):
    skipped = []
    station = station or choose_station()
    readings = []
    if METRIC:
        units = metric_units()
    else:
        units = {}
    for scan in scans:
        if not supported(scan):
            skipped.append(Problem(scan))
            continue
        record = decode(scan, units)
        if record.is_expired():
            continue
        reading = convert(record, station)
        readings.append((record, reading))

    rows = summarize(readings)
    return Report(rows=rows, skipped=skipped)
