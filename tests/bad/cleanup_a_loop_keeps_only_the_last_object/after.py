"""A loop keeps only the last object.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def export(rows, publish):
    folder = _lines_11_16(publish, rows)
    publish(folder)
    return folder


def _lines_11_16(publish, rows):
    folder = None  # split
    for row in rows:
        holder = make()
        root = holder.name
        folder = os.path.join(root, row)
        publish(folder)  # split
    return folder


def export_2(rows, publish):
    folder = _lines_22_27(rows)
    publish(folder)
    return folder


def _lines_22_27(rows):
    folder = None  # split
    for row in rows:
        holder = TemporaryDirectory()
        root = holder.name
        folder = os.path.join(root, row)
        holder.cleanup()  # split
    return folder
