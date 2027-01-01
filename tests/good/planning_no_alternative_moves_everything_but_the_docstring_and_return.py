"""No alternative moves everything but the docstring and return.

Check the split planner without calling a model.
"""


def load_title(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    return title


# Was: return title
# Now: label = title
# Now: return label
def load_title_2(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    label = title
    return label
