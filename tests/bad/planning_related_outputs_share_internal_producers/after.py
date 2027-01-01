"""Related outputs share internal producers.

Check the split planner without calling a model.
"""


def show(package):
    name, version = _lines_8_12(package)

    return display(name, version)


# WS213
def _lines_8_12(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return (name, version)
