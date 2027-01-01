"""Something else can keep the object.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Now: rows.owner = holder
def export(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.owner = holder
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: rows['owner'] = holder
def export_2(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows['owner'] = holder
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: rows.append(holder)
def export_3(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.append(holder)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: rows.enter_context(holder)
def export_4(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.enter_context(holder)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: rows.addCleanup(holder.cleanup)
def export_5(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.addCleanup(holder.cleanup)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: atexit.register(holder.cleanup)
def export_6(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    atexit.register(holder.cleanup)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
