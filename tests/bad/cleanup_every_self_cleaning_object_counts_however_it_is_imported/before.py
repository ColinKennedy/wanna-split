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
    holder = make.TemporaryDirectoryName()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory
def export_2(rows, settings, publish):
    holder = tempfile.TemporaryDirectory  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.mkdtemp()
def export_3(rows, settings, publish):
    holder = tempfile.mkdtemp()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryDirectory().name
def export_4(rows, settings, publish):
    holder = tempfile.TemporaryDirectory().name  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = describe(tempfile.TemporaryDirectory())
def export_5(rows, settings, publish):
    holder = describe(tempfile.TemporaryDirectory())  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = loop.create_connection(protocol, host, port)
def export_6(rows, settings, publish):
    holder = loop.create_connection(protocol, host, port)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = context.socket(kind)
def export_7(rows, settings, publish):
    holder = context.socket(kind)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
