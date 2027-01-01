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
    notify(output)


def publish_2(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            other.write(template)
    notify(paths)


def publish_3(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(other) as output:
            output.write(template)
    notify(paths)


def publish_4(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with path as output:
            output.write(template)
    notify(paths)


def publish_5(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with outer(), open_output(path) as output:
            output.write(template)
    notify(paths)


def publish_6(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            output.write(template)
            notify(path)
    notify(paths)


def publish_7(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            output.write(template)
            success = True
    notify(paths)


def publish_8(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as paths:
            paths.write(template)
    notify(paths)


# Was: ignored.update(source.read().splitlines())
# Now: ignored.update(source)
def filter_rows(values, records):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source)
            except OSError:
                pass
        else:
            ignored.add(item)
    return select(records, ignored)


# Was: ignored.update(source.read().splitlines())
# Now: ignored.update(source.pop())
def filter_rows_2(values, records):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.pop())
            except OSError:
                pass
        else:
            ignored.add(item)
    return select(records, ignored)


# Was: def filter_rows(values, records):
# Was: except OSError:
# Now: def filter_rows(values, records, errors):
# Now: except errors.pop():
def filter_rows_3(values, records, errors):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.read().splitlines())
            except errors.pop():
                pass
        else:
            ignored.add(item)
    return select(records, ignored)


# Was: ignored.add(item)
# Now: records.add(item)
def filter_rows_4(values, records):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.read().splitlines())
            except OSError:
                pass
        else:
            records.add(item)
    return select(records, ignored)


# Was: pass
# Now: ignored.clear()
def filter_rows_5(values, records):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.read().splitlines())
            except OSError:
                ignored.clear()
        else:
            ignored.add(item)
    return select(records, ignored)


# Was: ignored = set()
# Now: ignored = records
def filter_rows_6(values, records):
    ignored = records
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


# Was: return select(records, ignored)
# Now: return select(records, ignored, source)
def filter_rows_7(values, records):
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
    return select(records, ignored, source)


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
