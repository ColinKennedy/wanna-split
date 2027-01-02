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
    title = _lines_27_29(package)
    return format_heading(title)


# WS201
def _lines_27_29(package):
    path = package.manifest
    document = parse(path.read_text())
    title = document['title']
    return title
