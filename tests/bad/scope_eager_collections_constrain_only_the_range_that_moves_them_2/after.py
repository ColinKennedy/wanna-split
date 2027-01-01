"""Eager collections constrain only the range that moves them.

``Was`` compares with ``describe`` in
bad/scope_eager_collections_constrain_only_the_range_that_moves_them.
"""


# Was: before = sorted(field.name for field in fields)
# Was: after = sorted(field.unit for field in fields)
# Now: before = tuple(field.name for field in fields)
# Now: after = tuple(field.unit for field in fields)
def describe(record, fields):
    before = tuple(field.name for field in fields)
    label = _lines_14_16(record)
    after = tuple(field.unit for field in fields)
    return render(before, label, after)


# WS201
def _lines_14_16(record):
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
