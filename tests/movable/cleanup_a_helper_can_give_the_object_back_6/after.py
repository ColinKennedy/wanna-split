"""A helper can give the object back.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

The caller holds the folder by this name, by another or inside of a list.

``Was`` compares with ``export`` in
movable/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


def export(rows, settings, publish):
    finish, folder = _lines_16_21(settings)
    os.mkdir(folder)
    publish(folder, rows, finish)
    return len(rows, finish)


def _lines_16_21(settings):
    holder = tempfile.TemporaryDirectory()  # split
    def finish():
        holder.cleanup()
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (finish, folder)
