"""Every self cleaning object counts however it is imported.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

These only look like the functions of `socket`.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = make.TemporaryDirectoryName()
def export(rows, settings, publish):
    folder = _lines_18_21(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_18_21(settings):
    holder = make.TemporaryDirectoryName()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory
def export_2(rows, settings, publish):
    folder = _lines_30_33(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_30_33(settings):
    holder = tempfile.TemporaryDirectory  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.mkdtemp()
def export_3(rows, settings, publish):
    folder = _lines_42_45(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_42_45(settings):
    holder = tempfile.mkdtemp()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory().name
def export_4(rows, settings, publish):
    folder = _lines_54_57(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_54_57(settings):
    holder = tempfile.TemporaryDirectory().name  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = describe(tempfile.TemporaryDirectory())
def export_5(rows, settings, publish):
    folder = _lines_66_69(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_66_69(settings):
    holder = describe(tempfile.TemporaryDirectory())  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = loop.create_connection(protocol, host, port)
def export_6(rows, settings, publish):
    folder = _lines_78_81(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_78_81(settings):
    holder = loop.create_connection(protocol, host, port)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = context.socket(kind)
def export_7(rows, settings, publish):
    folder = _lines_90_93(settings)
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_90_93(settings):
    holder = context.socket(kind)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return folder
