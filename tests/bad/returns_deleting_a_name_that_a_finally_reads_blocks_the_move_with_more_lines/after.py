"""Deleting a name that a finally reads blocks the move.

Ranges that finish the caller, and single statements that compute one value.
"""


def load(path, options):
    return _lines_8_18(options, path)


def _lines_8_18(options, path):
    title = path.name
    try:
        if options.fast:
            document = parse(path)  # split
            label = document[title]
            del title
            return label.upper()  # split
        path.refresh()
    finally:
        path.close(title)
    return path.name
