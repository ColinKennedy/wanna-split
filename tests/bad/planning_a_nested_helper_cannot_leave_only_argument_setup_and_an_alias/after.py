"""A nested helper cannot leave only argument setup and an alias.

Check the split planner without calling a model.
"""


def display(package):
    title = _lines_8_14(package)
    return format_heading(title)


# WS201
def _lines_8_11(package):
    path = package.manifest

    contents = path.read_text()
    document = parse(contents)
    return document


# WS201
def _lines_8_14(package):
    document = _lines_8_11(package)
    value = document['title']

    title = value
    return title
