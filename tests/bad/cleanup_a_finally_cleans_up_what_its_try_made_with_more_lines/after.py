"""A finally cleans up what its try made.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def export(rows, publish):
    return _lines_11_19(publish, rows)


def _lines_11_19(publish, rows):
    count = 0  # split
    try:
        holder = TemporaryDirectory()
        root = holder.name
        count = publish(root, rows)
    finally:
        report(rows)  # split
    report(count)
    return count
