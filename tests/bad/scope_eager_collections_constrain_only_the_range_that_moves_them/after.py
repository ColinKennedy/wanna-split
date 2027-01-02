"""Eager collections constrain only the range that moves them."""


def describe(record, fields):
    before = sorted(field.name for field in fields)
    label = _lines_6_8(record)
    after = sorted(field.unit for field in fields)
    return render(before, label, after)


# WS201
def _lines_6_8(record):
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
