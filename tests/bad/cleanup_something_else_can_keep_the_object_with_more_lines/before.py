"""Something else can keep the object.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Now: rows.owner = holder.name
def export(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.owner = holder.name
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: rows.append(holder.name)
def export_2(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    rows.append(holder.name)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: describe(holder)
def export_3(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    describe(holder)
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Now: if rows: rows.owner = holder
def export_4(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    if rows: rows.owner = holder
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
