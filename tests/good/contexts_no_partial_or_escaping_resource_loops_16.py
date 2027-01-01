"""No partial or escaping resource loops.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``filter_rows`` in
bad/contexts_direct_and_resource_backed_items_feed_one_private_collection.
"""


# Was: def filter_rows(values, records):
# Now: def filter_rows(values, records, set):
def filter_rows_8(values, records, set):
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
