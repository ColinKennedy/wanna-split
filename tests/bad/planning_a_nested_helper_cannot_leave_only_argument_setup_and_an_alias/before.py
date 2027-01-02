"""A nested helper cannot leave only argument setup and an alias.

Check the split planner without calling a model.
"""


def display(package):
    path = package.manifest

    contents = path.read_text()
    document = parse(contents)
    value = document['title']

    title = value
    return format_heading(title)
