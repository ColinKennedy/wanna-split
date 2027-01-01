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
    raw = item.name
    clean = raw.strip()
    if clean:
        text = clean
    elif raw:
        text = repr(raw)
    else:
        text = 'unnamed'
    line = text.ljust(width)
    return line + item.suffix
