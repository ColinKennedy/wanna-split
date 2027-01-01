"""An enclosing try only matters if it reads what moved.

Ranges that finish the caller, and single statements that compute one value.
"""


def load(path, options):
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
    title = path.name
    try:
        if options.fast:
            document = parse(path)
            title = document['title']
            label = title.strip()
            return label.upper()
        path.refresh()
    finally:
        path.close(title)
    return path.name


# Was: finally:
# Now: except KeyError:
def load_2(path, options):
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
    title = path.name
    try:
        if options.fast:
            document = parse(path)
            title = document['title']
            label = title.strip()
            return label.upper()
        path.refresh()
    except KeyError:
        path.close(title)
    return path.name
