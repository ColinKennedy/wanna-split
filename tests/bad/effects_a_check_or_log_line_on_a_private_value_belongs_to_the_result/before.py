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
    path = join(package.root, NAME)
    if not exists(path):
        raise Missing(NAME)
    content = read(path)
    title = parse(content)['title']
    return format_heading(title)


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
    path = join(package.root, NAME)
    LOGGER.debug('Reading %s', path)
    content = read(path)
    title = parse(content)['title']
    return format_heading(title)
