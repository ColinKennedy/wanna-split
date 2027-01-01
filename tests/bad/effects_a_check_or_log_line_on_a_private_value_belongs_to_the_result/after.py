"""A check or log line on a private value belongs to the result.

Check updates to values from outside a range, and helpers that give nothing
back.
"""


def load(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    title = _lines_26_30(package)
    return format_heading(title)


# WS202
def _lines_26_28(package):
    path = join(package.root, NAME)
    if not exists(path):
        raise Missing(NAME)
    return path


# WS201
def _lines_26_30(package):
    path = _lines_26_28(package)
    content = read(path)
    title = parse(content)['title']
    return title


# Was: if not exists(path):
# Was: raise Missing(NAME)
# Now: prepare()
# Now: LOGGER.debug('Reading %s', path)
def load_2(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    title = _lines_57_60(package)
    return format_heading(title)


# WS201
def _lines_57_60(package):
    path = join(package.root, NAME)
    LOGGER.debug('Reading %s', path)
    content = read(path)
    title = parse(content)['title']
    return title
