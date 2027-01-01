"""A completed context does not hide a later independent calculation."""


def publish(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
    records = parse(raw)
    header = title(records)
    section = _lines_9_14(catalog, order, records)
    return header + section


# WS201
def _lines_9_14(catalog, order, records):
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=order)
        section = ' '.join(rows)
    return section
