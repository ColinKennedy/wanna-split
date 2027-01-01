"""Every way to bind the object counts.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder: Folder = TemporaryDirectory()
def export(rows, settings, publish):
    return _lines_16_22(publish, rows, settings)


def _lines_16_22(publish, rows, settings):
    holder: Folder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: first = holder = TemporaryDirectory()
def export_2(rows, settings, publish):
    return _lines_28_34(publish, rows, settings)


def _lines_28_34(publish, rows, settings):
    first = holder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = settings['folder'] or TemporaryDirectory()
def export_3(rows, settings, publish):
    return _lines_40_46(publish, rows, settings)


def _lines_40_46(publish, rows, settings):
    holder = settings['folder'] or TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = TemporaryDirectory() if settings else None
def export_4(rows, settings, publish):
    return _lines_52_58(publish, rows, settings)


def _lines_52_58(publish, rows, settings):
    holder = TemporaryDirectory() if settings else None  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder, other = TemporaryDirectory(), None
def export_5(rows, settings, publish):
    return _lines_64_70(publish, rows, settings)


def _lines_64_70(publish, rows, settings):
    holder, other = TemporaryDirectory(), None  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: print(holder := TemporaryDirectory())
def export_6(rows, settings, publish):
    return _lines_76_82(publish, rows, settings)


def _lines_76_82(publish, rows, settings):
    print(holder := TemporaryDirectory())  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Was: root = holder.name
# Now: holders = [TemporaryDirectory() for _ in rows]
# Now: root = holders[0].name
def export_7(rows, settings, publish):
    return _lines_90_96(publish, rows, settings)


def _lines_90_96(publish, rows, settings):
    holders = [TemporaryDirectory() for _ in rows]  # split
    root = holders[0].name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
