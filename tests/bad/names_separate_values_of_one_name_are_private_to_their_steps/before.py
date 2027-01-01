"""Separate values of one name are private to their steps.

Tell values that stay inside a range from names that the caller still needs.
"""


def install(plugin, theme):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)  # split
    path = locate(theme)
    name = path.stem
    second = load(name, path)
    return combine(first, second)


def install_2(plugin, theme):
    path = locate(plugin)
    name = path.stem
    first = load(name, path)
    path = locate(theme)  # split
    name = path.stem
    second = load(name, path)  # split
    return combine(first, second)


def install_3(plugin, theme):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)
    path = locate(theme)
    name = path.stem
    second = load(name, path)  # split
    return combine(first, second)
