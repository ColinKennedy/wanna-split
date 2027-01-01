"""A with block cleans up by itself.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def export(rows, settings, publish):
    count = _lines_11_15(publish, rows, settings)
    report(count)
    return count


def _lines_11_15(publish, rows, settings):
    with tempfile.TemporaryDirectory() as root:  # split
        slug = settings['title'].strip()
        folder = os.path.join(root, slug)
        os.mkdir(folder)
        count = publish(folder, rows)  # split
    return count
