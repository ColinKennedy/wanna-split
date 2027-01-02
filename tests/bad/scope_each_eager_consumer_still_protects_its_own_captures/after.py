"""Each eager consumer still protects its own captures."""


def describe(record, fields):
    labels = _lines_5_7(record)
    units = sorted(field.unit for field in fields)
    return render(labels, units)


# WS201
def _lines_5_7(record):
    raw = record.name
    normalized = raw.strip()
    labels = normalized.upper()
    return labels
