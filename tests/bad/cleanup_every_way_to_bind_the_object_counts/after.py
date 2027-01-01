"""Every way to bind the object counts.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder: Folder = make_directory()
def export(rows, settings, publish):
    folder = _lines_16_19(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_16_19(settings):
    holder: Folder = make_directory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: first = holder = make_directory()
def export_2(rows, settings, publish):
    folder = _lines_28_31(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_28_31(settings):
    first = holder = make_directory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = settings['folder'] or make_directory()
def export_3(rows, settings, publish):
    folder = _lines_40_43(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_40_43(settings):
    holder = settings['folder'] or make_directory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = make_directory() if settings else None
def export_4(rows, settings, publish):
    folder = _lines_52_55(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_52_55(settings):
    holder = make_directory() if settings else None  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder, other = make_directory(), None
def export_5(rows, settings, publish):
    folder = _lines_64_67(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_64_67(settings):
    holder, other = make_directory(), None  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: print(holder := make_directory())
def export_6(rows, settings, publish):
    folder = _lines_76_79(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_76_79(settings):
    print(holder := make_directory())  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Was: root = holder.name
# Now: holders = [make_directory() for _ in rows]
# Now: root = holders[0].name
def export_7(rows, settings, publish):
    folder = _lines_90_93(rows, settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_90_93(rows, settings):
    holders = [make_directory() for _ in rows]  # split
    root = holders[0].name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder
