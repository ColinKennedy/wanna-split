"""A completed context does not hide a later independent calculation."""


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
