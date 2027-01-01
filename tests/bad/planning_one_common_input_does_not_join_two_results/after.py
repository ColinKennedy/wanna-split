"""One common input does not join two results.

Check the split planner without calling a model.

``Was`` compares with ``show`` in
good/planning_interleaved_operations_cannot_be_reordered.py.
"""


# Was: content = path.read_text()
# Was: name = parse_name(content)
# Now: content = path.read_text()
# Now: name = parse_name(content)
def show(package):
    name = _lines_15_17(package)
    version = _lines_18_20(package)
    return display(name, version)


# WS201
def _lines_15_17(package):
    path = package.path
    content = path.read_text()
    name = parse_name(content)
    return name


# WS201
def _lines_18_20(package):
    tags = package.tags
    latest = max(tags)
    version = parse_version(latest)
    return version
