"""Direct and resource backed items feed one private collection.

A manager may suppress an exception even when its name gives no hint.
"""


def filter_rows(values, records):
    ignored = _lines_8_17(values)
    return select(records, ignored)


# WS201
def _lines_8_17(values):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.read().splitlines())
            except OSError:
                pass
        else:
            ignored.add(item)
    return ignored
