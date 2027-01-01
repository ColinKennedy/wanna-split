"""A value that is read later is an output.

Tell values that stay inside a range from names that the caller still needs.

The first path is still replaced before anything reads it.

``Was`` compares with ``install`` in
bad/names_seams_count_places_without_a_shared_value.
"""


# Was: return combine(first, second)
# Now: return combine(first, second, path)
def install(plugin, theme):
    path = locate(plugin)
    name = path.stem
    first = load(name, path)
    path = locate(theme)  # split
    name = path.stem
    second = load(name, path)  # split
    return combine(first, second, path)


# Was: return combine(first, second)
# Now: return combine(first, second, path)
def install_2(plugin, theme):
    path = locate(plugin)  # split
    name = path.stem
    first = load(name, path)  # split
    path = locate(theme)
    name = path.stem
    second = load(name, path)
    return combine(first, second, path)
