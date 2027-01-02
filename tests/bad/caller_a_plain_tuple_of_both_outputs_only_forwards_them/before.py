"""A plain tuple of both outputs only forwards them.

A useful helper leaves another meaningful step in its caller.
"""


def details(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return name, version
