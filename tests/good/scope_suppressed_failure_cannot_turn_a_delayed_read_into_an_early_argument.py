"""Suppressed failure cannot turn a delayed read into an early argument.

``Was`` compares with ``publish`` in
bad/scope_a_completed_context_does_not_hide_a_later_independent_calculation.
"""


# Was: rows = render(choices, order=order)
# Now: rows = render(choices, order=raw)
def publish(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
    records = parse(raw)
    header = title(records)
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=raw)
        section = ' '.join(rows)
    return header + section


# Was: rows = render(choices, order=order)
# Now: rows = render(choices, order=stream)
def publish_2(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
    records = parse(raw)
    header = title(records)
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=stream)
        section = ' '.join(rows)
    return header + section


# Now: del order
def publish_3(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
        del order
    records = parse(raw)
    header = title(records)
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=order)
        section = ' '.join(rows)
    return header + section


# Was: records = parse(raw)
# Now: records = parse(raw)
def publish_4(path, catalog, order):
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
