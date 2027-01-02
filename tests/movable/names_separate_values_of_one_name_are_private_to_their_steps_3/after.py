"""Separate values of one name are private to their steps.

Tell values that stay inside a range from names that the caller still needs.
"""


def install(plugin, theme):
    first, second = _lines_8_13(plugin, theme)
    return combine(first, second)


def _lines_8_13(plugin, theme):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)
    path = locate(theme)
    name = path.stem
    second = load(name, path)  # split
    return (first, second)
