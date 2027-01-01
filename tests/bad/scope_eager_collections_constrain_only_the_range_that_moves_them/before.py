"""Eager collections constrain only the range that moves them."""


def describe(record, fields):
    before = sorted(field.name for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = sorted(field.unit for field in fields)
    return render(before, label, after)
