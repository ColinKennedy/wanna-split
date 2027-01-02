"""No partial or escaping resource loops.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``filter_rows`` in
bad/contexts_direct_and_resource_backed_items_feed_one_private_collection.
"""


def publish(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            output.write(template)
            success = True
    notify(paths)
