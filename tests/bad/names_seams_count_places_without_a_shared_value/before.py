"""Seams count places without a shared value.

Tell values that stay inside a range from names that the caller still needs.

Only the seam between the two steps is loose. Both use path and name, but no
value of either name crosses it.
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
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)
    path = locate(theme)
    name = path.stem
    second = load(name, path)  # split
    return combine(first, second)
