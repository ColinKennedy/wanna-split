"""A real decision or transformation can remain in the return.

Check the split planner without calling a model.

``Was`` compares with ``load_title`` in
good/planning_no_alternative_moves_everything_but_the_docstring_and_return.py.
"""


# Was: return title
# Now: return title or package.name
def load_title(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title or package.name


# Was: return title
# Now: return title.upper()
def load_title_2(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title.upper()


# Was: return title
# Now: return format_heading(title)
def load_title_3(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return format_heading(title)
