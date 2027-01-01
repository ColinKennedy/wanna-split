"""Separate values of one name are private to their steps.

Tell values that stay inside a range from names that the caller still needs.
"""


def install(plugin, theme):
    first = _lines_8_10(plugin)
    path = locate(theme)
    name = path.stem
    second = load(name, path)
    return combine(first, second)


def _lines_8_10(plugin):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)  # split
    return first
