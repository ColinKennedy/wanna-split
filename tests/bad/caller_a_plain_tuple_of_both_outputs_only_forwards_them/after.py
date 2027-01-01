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


# Was: return name, version
# Now: return Record(name=name, version=version)
def details_2(package):
    document = _lines_19_21(package)
    name = document['name']
    version = document['version']
    return Record(name=name, version=version)


# WS201
def _lines_19_21(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document


# Was: return name, version
# Now: return Record(version=version, name=name)
def details_3(package):
    document = _lines_30_32(package)
    name = document['name']
    version = document['version']
    return Record(version=version, name=name)


# WS201
def _lines_30_32(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document


# Was: return name, version
# Now: return Record(name=name, version=normalize(version))
def details_4(package):
    document = _lines_41_43(package)
    name = document['name']
    version = document['version']
    return Record(name=name, version=normalize(version))


# WS201
def _lines_41_43(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document


# Was: return name, version
# Now: return Record(name=name, version=version, path=package.path)
def details_5(package):
    document = _lines_52_54(package)
    name = document['name']
    version = document['version']
    return Record(name=name, version=version, path=package.path)


# WS201
def _lines_52_54(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    return document
