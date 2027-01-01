"""Interleaved operations cannot be reordered.

Check the split planner without calling a model.
"""


def show(package):
    path = package.path
    tags = package.tags
    content = path.read_text()
    latest = max(tags)
    name = parse_name(content)
    version = parse_version(latest)
    return display(name, version)
