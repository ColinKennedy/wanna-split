"""A finally cleans up what its try made.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def export(rows, publish):
    count = _lines_11_17(publish, rows)
    report(count)
    return count


def _lines_11_17(publish, rows):
    count = 0  # split
    try:
        holder = TemporaryDirectory()
        root = holder.name
        count = publish(root, rows)
    finally:
        holder.cleanup()  # split
    return count


def export_2(rows, publish):
    count = _lines_23_29(publish, rows)
    report(count)
    return count


def _lines_23_29(publish, rows):
    count = 0  # split
    try:
        holder = make()
        root = holder.name
        count = publish(root, rows)
    finally:
        report(rows)  # split
    return count
