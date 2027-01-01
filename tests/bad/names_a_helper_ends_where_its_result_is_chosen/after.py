"""A helper ends where its result is chosen.

Tell values that stay inside a range from names that the caller still needs.
"""


def describe(item, width):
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
    text = _lines_21_28(item)
    line = text.ljust(width)
    return line + item.suffix


# WS201
def _lines_21_28(item):
    raw = item.name
    clean = raw.strip()
    if clean:
        text = clean
    elif raw:
        text = repr(raw)
    else:
        text = 'unnamed'
    return text
