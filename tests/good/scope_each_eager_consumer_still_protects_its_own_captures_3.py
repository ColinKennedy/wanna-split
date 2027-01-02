"""Each eager consumer still protects its own captures."""


def describe(record, fields):
    raw = record.name
    normalized = raw.strip()
    labels = any(normalized.format(field) for field in fields)
    units = sorted(field.unit for field in fields)
    return render(labels, units)
