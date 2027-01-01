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
    path = package.path
    content = path.read_text()
    name = parse_name(content)
    tags = package.tags
    latest = max(tags)
    version = parse_version(latest)
    return display(name, version)
