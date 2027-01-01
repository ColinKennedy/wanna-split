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


# Was: before = sorted(field.name for field in fields)
# Was: after = sorted(field.unit for field in fields)
# Now: before = tuple(field.name for field in fields)
# Now: after = tuple(field.unit for field in fields)
def describe_2(record, fields):
    before = tuple(field.name for field in fields)
    label = _lines_19_21(record)
    after = tuple(field.unit for field in fields)
    return render(before, label, after)


# WS201
def _lines_19_21(record):
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    return label


# Was: after = sorted(field.unit for field in fields)
# Now: after = sorted(label.format(field.unit) for field in fields)
def describe_3(record, fields):
    before = sorted(field.name for field in fields)
    label = _lines_30_32(record)
    after = sorted(label.format(field.unit) for field in fields)
    return render(before, label, after)


# WS201
def _lines_30_32(record):
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
