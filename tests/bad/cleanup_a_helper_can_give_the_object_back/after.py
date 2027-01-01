"""A helper can give the object back.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

The caller holds the folder by this name, by another or inside of a list.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: publish(folder, rows)
# Was: return len(rows)
# Now: publish(folder, rows, holder)
# Now: return len(rows, holder)
def export(rows, settings, publish):
    folder, holder = _lines_20_23(settings)
    os.mkdir(folder)
    publish(folder, rows, holder)
    return len(rows, holder)


def _lines_20_23(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


def export_2(rows, settings, publish):
    folder, owner = _lines_30_33(settings)
    os.mkdir(folder)
    publish(folder, rows, owner)
    return len(rows, owner)


def _lines_30_33(settings):
    holder = tempfile.TemporaryDirectory()  # split
    owner = holder; root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, owner)


def export_3(rows, settings, publish):
    folder, owner = _lines_40_43(settings)
    os.mkdir(folder)
    publish(folder, rows, owner)
    return len(rows, owner)


def _lines_40_43(settings):
    holder = tempfile.TemporaryDirectory()  # split
    owner = [holder, slug]; root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, owner)


def export_4(rows, settings, publish):
    folder, owner = _lines_50_53(settings)
    os.mkdir(folder)
    publish(folder, rows, owner)
    return len(rows, owner)


def _lines_50_53(settings):
    holder = tempfile.TemporaryDirectory()  # split
    owner = {'folder': holder}; root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, owner)


def export_5(rows, settings, publish):
    folder, owner = _lines_60_63(settings)
    os.mkdir(folder)
    publish(folder, rows, owner)
    return len(rows, owner)


def _lines_60_63(settings):
    owner = holder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, owner)


def export_6(rows, settings, publish):
    finish, folder = _lines_70_75(settings)
    os.mkdir(folder)
    publish(folder, rows, finish)
    return len(rows, finish)


def _lines_70_75(settings):
    holder = tempfile.TemporaryDirectory()  # split
    def finish():
        holder.cleanup()
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (finish, folder)
