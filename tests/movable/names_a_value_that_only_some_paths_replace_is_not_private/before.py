"""A value that only some paths replace is not private.

Tell values that stay inside a range from names that the caller still needs.
"""


def choose(path, fast):
    name = path.stem
    show(name)
    if fast:  # split
        name = shorten(path)
    label = title(name)  # split
    return label
