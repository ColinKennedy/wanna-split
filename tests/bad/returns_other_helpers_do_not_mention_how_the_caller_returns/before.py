"""Other helpers do not mention how the caller returns.

Ranges that finish the caller, and single statements that compute one value.
"""


def load(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    path = package.manifest
    document = parse(path.read_text())
    title = document['title']
    return format_heading(title)
