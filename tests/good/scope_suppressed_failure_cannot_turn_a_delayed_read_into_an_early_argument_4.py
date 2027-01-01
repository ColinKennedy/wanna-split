"""Suppressed failure cannot turn a delayed read into an early argument.

``Was`` compares with ``publish`` in
bad/scope_a_completed_context_does_not_hide_a_later_independent_calculation.
"""


# Was: records = parse(raw)
# Now: records = parse(raw)
def publish(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
        records = parse(raw)
    header = title(records)
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=order)
        section = ' '.join(rows)
    return header + section
