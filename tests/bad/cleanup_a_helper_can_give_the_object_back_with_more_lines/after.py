"""A helper can give the object back.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

The caller holds the folder by this name, by another or inside of a list.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


def export(rows, settings, publish):
    return _lines_16_22(publish, rows, settings)


def _lines_16_22(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    owner = holder.name; root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows, owner)
    return len(rows, owner)


# Was: holder = tempfile.TemporaryDirectory()
# Was: os.mkdir(folder)
# Now: owner = holder = TemporaryDirectory()
# Now: del holder
def export_2(rows, settings, publish):
    return _lines_30_36(publish, rows, settings)


def _lines_30_36(publish, rows, settings):
    owner = holder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    del holder  # split
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: owner = holder = TemporaryDirectory()
def export_3(rows, settings, publish):
    return _lines_42_48(publish, rows, settings)


def _lines_42_48(publish, rows, settings):
    owner = holder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
