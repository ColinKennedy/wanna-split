"""A check or log line on a private value belongs to the result.

Check updates to values from outside a range, and helpers that give nothing
back.

``Was`` compares with ``load`` in
bad/effects_a_check_or_log_line_on_a_private_value_belongs_to_the_result.
"""


# Was: if not exists(path):
# Was: raise Missing(NAME)
# Now: prepare()
# Now: LOGGER.debug('Reading %s', path)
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
    prepare()
    title = _lines_34_37(package)
    return format_heading(title)


# WS201
def _lines_34_37(package):
    path = join(package.root, NAME)
    LOGGER.debug('Reading %s', path)
    content = read(path)
    title = parse(content)['title']
    return title
