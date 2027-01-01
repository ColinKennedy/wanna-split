"""An enclosing manager or finalizer could observe an incomplete collection.

A manager may suppress an exception even when its name gives no hint.
"""


def filter_rows(values, records):
    with outer():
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
    return select(records, ignored)


def filter_rows_2(values, records):
    try:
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
    finally:
        audit(ignored)
    return select(records, ignored)
