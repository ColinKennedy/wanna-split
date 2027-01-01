"""Related outputs share internal producers.

Check the split planner without calling a model.
"""


def show(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']

    return display(name, version)
