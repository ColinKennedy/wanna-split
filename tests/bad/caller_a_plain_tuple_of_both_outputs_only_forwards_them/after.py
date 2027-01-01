"""A plain tuple of both outputs only forwards them.

A useful helper leaves another meaningful step in its caller.
"""


def details(package):
    document = _lines_8_10(package)
    name = document['name']
    version = document['version']
    return name, version


# WS201
def _lines_8_10(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document
