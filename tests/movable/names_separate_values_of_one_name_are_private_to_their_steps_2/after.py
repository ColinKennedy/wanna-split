"""Separate values of one name are private to their steps.

Tell values that stay inside a range from names that the caller still needs.
"""


def install(plugin, theme):
    path = locate(plugin)
    name = path.stem
    first = load(name, path)
    second = _lines_11_13(theme)
    return combine(first, second)


def _lines_11_13(theme):
    path = locate(theme)  # split
    name = path.stem
    second = load(name, path)  # split
    return second
