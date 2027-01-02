"""Flat fields can finish without pruning or another builder.

A returned mapping can have several independently populated sections.
"""


def configure(options):
    document = {'plot': {'title': None}, 'table': {'columns': None}}
    _lines_9_16(document, options)

    _lines_18_24(document, options)
    return document


# WS209, changes document
def _lines_9_16(document, options):
    graph = document['plot']
    limits = bounds(options.series)
    graph['min'] = limits.low
    graph['max'] = limits.high
    if limits.label:
        graph['title'] = limits.label
    else:
        del graph['title']


# WS209, changes document
def _lines_18_24(document, options):
    grid = document['table']
    rows = read_rows(options.source)
    grid['size'] = len(rows)
    if rows:
        grid['columns'] = infer_columns(rows)
    else:
        del grid['columns']
