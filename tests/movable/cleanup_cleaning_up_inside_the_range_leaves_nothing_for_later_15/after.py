"""Cleaning up inside the range leaves nothing for later.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

A caller that still cleans up has to get the object back.

``Was`` compares with ``export`` in
movable/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: os.mkdir(folder)
# Now: with contextlib.closing(holder):
# Now: pass
def export(rows, settings, publish):
    folder, holder = _lines_19_22(settings)
    with contextlib.closing(holder):
        pass
    publish(folder, rows)
    return len(rows)


def _lines_19_22(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)
