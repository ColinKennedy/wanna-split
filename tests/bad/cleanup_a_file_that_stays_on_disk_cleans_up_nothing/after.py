"""A file that stays on disk cleans up nothing.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.NamedTemporaryFile(delete=False)
def export(rows, settings, publish):
    folder = _lines_16_19(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_16_19(settings):
    holder = tempfile.NamedTemporaryFile(delete=False)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory(delete=False)
def export_2(rows, settings, publish):
    folder = _lines_28_31(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_28_31(settings):
    holder = tempfile.TemporaryDirectory(delete=False)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder
