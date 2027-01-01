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


# Was: return name, version
# Now: return Record(name=name, version=version)
def details_2(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return Record(name=name, version=version)


# Was: return name, version
# Now: return Record(version=version, name=name)
def details_3(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return Record(version=version, name=name)


# Was: return name, version
# Now: return Record(name=name, version=normalize(version))
def details_4(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return Record(name=name, version=normalize(version))


# Was: return name, version
# Now: return Record(name=name, version=version, path=package.path)
def details_5(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return Record(name=name, version=version, path=package.path)
