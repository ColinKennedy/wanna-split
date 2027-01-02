"""A value that is read later is an output.

Tell values that stay inside a range from names that the caller still needs.

The first path is still replaced before anything reads it.

``Was`` compares with ``install`` in
movable/names_seams_count_places_without_a_shared_value.
"""


# Was: return combine(first, second)
# Now: return combine(first, second, path)
def install(plugin, theme):
    first = _lines_15_17(plugin)
    path = locate(theme)
    name = path.stem
    second = load(name, path)
    return combine(first, second, path)


def _lines_15_17(plugin):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)  # split
    return first
