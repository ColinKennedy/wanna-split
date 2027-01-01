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
        document = parse(path)
        title = document['title']
        label = title.strip()
        if label:
            return label.upper()


# Was: prepare()
# Now: return ''
def close_2(path, options):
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
        document = parse(path)
        title = document['title']
        label = title.strip()
        if label:
            return label.upper()
        return ''
