"""A value that only some paths replace is not private.

Tell values that stay inside a range from names that the caller still needs.
"""


def choose(path, fast):
    name = path.stem
    show(name)
    label = _lines_10_12(fast, name, path)
    return label


def _lines_10_12(fast, name, path):
    if fast:  # split
        name = shorten(path)
    label = title(name)  # split
    return label
