"""A real decision or transformation can remain in the return.

Check the split planner without calling a model.

``Was`` compares with ``load_title`` in
good/planning_no_alternative_moves_everything_but_the_docstring_and_return.py.
"""


# Was: return title
# Now: return title or package.name
def load_title(package):
    """Read the package title."""
    title = _lines_14_16(package)
    return title or package.name


# WS201
def _lines_14_16(package):
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title


# Was: return title
# Now: return title.upper()
def load_title_2(package):
    """Read the package title."""
    title = _lines_24_26(package)
    return title.upper()


# WS201
def _lines_24_26(package):
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title


# Was: return title
# Now: return format_heading(title)
def load_title_3(package):
    """Read the package title."""
    title = _lines_34_36(package)
    return format_heading(title)


# WS201
def _lines_34_36(package):
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title
