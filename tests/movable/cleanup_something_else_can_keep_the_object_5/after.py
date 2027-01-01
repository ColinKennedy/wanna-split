"""Something else can keep the object.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
movable/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Now: rows.addCleanup(holder.cleanup)
def export(rows, settings, publish):
    folder = _lines_15_19(rows, settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_15_19(rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    rows.addCleanup(holder.cleanup)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder
