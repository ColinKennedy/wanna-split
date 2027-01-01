"""A plain tuple of both outputs only forwards them.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``details`` in
bad/caller_a_plain_tuple_of_both_outputs_only_forwards_them.
"""


# Was: return name, version
# Now: return Record(name=name, version=version, path=package.path)
def details(package):
    document = _lines_13_15(package)
    name = document['name']
    version = document['version']
    return Record(name=name, version=version, path=package.path)


# WS201
def _lines_13_15(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document
