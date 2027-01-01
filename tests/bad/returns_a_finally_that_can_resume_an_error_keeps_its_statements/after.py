"""A finally that can resume an error keeps its statements.

Ranges that finish the caller, and single statements that compute one value.

Falling off the end raises the original error again. A `return` hides it.
"""


def close(path, options):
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
    try:
        path.refresh()
    finally:
        label = _lines_28_30(path)
        if label:
            return label.upper()


# WS201
def _lines_28_30(path):
    document = parse(path)
    title = document['title']
    label = title.strip()
    return label
