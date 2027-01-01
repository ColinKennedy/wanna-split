"""No alternative moves everything but the docstring and return.

Check the split planner without calling a model.

``Was`` compares with ``load_title`` in
good/planning_no_alternative_moves_everything_but_the_docstring_and_return_2.py.
"""


# Was: return title
# Now: label = title
# Now: result = label
# Now: return result
def load_title(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    result = _lines_18_20(document)
    return result


# WS201
def _lines_18_20(document):
    title = document["title"]
    label = title
    result = label
    return result
