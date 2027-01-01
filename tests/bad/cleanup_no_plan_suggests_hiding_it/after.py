"""No plan suggests hiding it.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def export(rows, publish, settings):
    folder = _lines_11_15(settings)

    os.mkdir(folder)
    publish(folder)
    for row in rows:
        publish(row)
    return folder


# WS201
def _lines_11_15(settings):
    holder = make_directory()
    root = holder.name
    title = settings['title'].strip()
    slug = title.lower()
    folder = root + '/' + slug
    return folder


def export_2(rows, publish, settings):
    holder = tempfile.TemporaryDirectory()
    folder = _lines_26_29(holder, settings)

    os.mkdir(folder)
    publish(folder)
    for row in rows:
        publish(row)
    return folder


# WS201
def _lines_26_29(holder, settings):
    root = holder.name
    title = settings['title'].strip()
    slug = title.lower()
    folder = root + '/' + slug
    return folder
