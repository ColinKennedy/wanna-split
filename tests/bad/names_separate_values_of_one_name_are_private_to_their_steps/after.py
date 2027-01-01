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


def install_2(plugin, theme):
    path = locate(plugin)
    name = path.stem
    first = load(name, path)
    second = _lines_21_23(theme)
    return combine(first, second)


def _lines_21_23(theme):
    path = locate(theme)  # split
    name = path.stem
    second = load(name, path)  # split
    return second


def install_3(plugin, theme):
    first, second = _lines_28_33(plugin, theme)
    return combine(first, second)


def _lines_28_33(plugin, theme):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)
    path = locate(theme)
    name = path.stem
    second = load(name, path)  # split
    return (first, second)
