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
