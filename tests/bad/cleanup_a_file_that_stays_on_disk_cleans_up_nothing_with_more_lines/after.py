"""A file that stays on disk cleans up nothing.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.NamedTemporaryFile(delete=True)
def export(rows, settings, publish):
    return _lines_16_22(publish, rows, settings)


def _lines_16_22(publish, rows, settings):
    holder = tempfile.NamedTemporaryFile(delete=True)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.NamedTemporaryFile(delete=settings['delete'])
def export_2(rows, settings, publish):
    return _lines_28_34(publish, rows, settings)


def _lines_28_34(publish, rows, settings):
    holder = tempfile.NamedTemporaryFile(delete=settings['delete'])  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory(delete=True)
def export_3(rows, settings, publish):
    return _lines_40_46(publish, rows, settings)


def _lines_40_46(publish, rows, settings):
    holder = tempfile.TemporaryDirectory(delete=True)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory(delete=settings['delete'])
def export_4(rows, settings, publish):
    return _lines_52_58(publish, rows, settings)


def _lines_52_58(publish, rows, settings):
    holder = tempfile.TemporaryDirectory(delete=settings['delete'])  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
