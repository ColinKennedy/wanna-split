"""Cleaning up inside the range leaves nothing for later.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

A caller that still cleans up has to get the object back.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


def export(rows, settings, publish):
    return _lines_16_25(publish, rows, settings)


def _lines_16_25(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    try:
        holder.cleanup()
    except OSError:
        pass  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: holder.refresh()
def export_2(rows, settings, publish):
    return _lines_31_37(publish, rows, settings)


def _lines_31_37(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    holder.refresh()  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: if folder:
# Now: holder.cleanup()
def export_3(rows, settings, publish):
    return _lines_44_51(publish, rows, settings)


def _lines_44_51(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    if folder:
        holder.cleanup()  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with settings:
# Now: pass
def export_4(rows, settings, publish):
    return _lines_58_65(publish, rows, settings)


def _lines_58_65(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with settings:
        pass  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with settings:
# Now: pass
def export_5(rows, settings, publish):
    return _lines_72_79(publish, rows, settings)


def _lines_72_79(publish, rows, settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    with settings:
        pass
    publish(folder, rows)
    return len(rows)
