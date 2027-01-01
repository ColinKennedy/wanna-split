"""Eager collections constrain only the range that moves them.

``Was`` compares with ``describe`` in
bad/scope_eager_collections_constrain_only_the_range_that_moves_them.
"""


# Was: def describe(record, fields):
# Now: def describe(record, fields, sorted):
def describe(record, fields, sorted):
    before = sorted(field.name for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = sorted(field.unit for field in fields)
    return render(before, label, after)


# Was: before = sorted(field.name for field in fields)
# Now: before = sorted((last := field.name) for field in fields)
def describe_2(record, fields):
    before = sorted((last := field.name) for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = sorted(field.unit for field in fields)
    return render(before, label, after)


# Was: after = sorted(field.unit for field in fields)
# Now: after = sorted(raw.format(field.unit) for field in fields)
def describe_3(record, fields):
    before = sorted(field.name for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = sorted(raw.format(field.unit) for field in fields)
    return render(before, label, after)


# Was: before = sorted(field.name for field in fields)
# Was: after = sorted(field.unit for field in fields)
# Now: before = (field.name for field in fields)
# Now: after = (field.unit for field in fields)
def describe_4(record, fields):
    before = (field.name for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = (field.unit for field in fields)
    return render(before, label, after)
