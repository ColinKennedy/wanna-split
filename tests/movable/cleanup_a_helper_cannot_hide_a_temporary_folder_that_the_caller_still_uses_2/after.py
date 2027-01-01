"""A helper cannot hide a temporary folder that the caller still uses.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

Without the folder, the same steps can still move.
"""


def export(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()
    folder = _lines_14_16(holder, settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_14_16(holder, settings):
    root = holder.name  # split
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder
