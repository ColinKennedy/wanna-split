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
# Now: holder = TemporaryDirectory()
def export(rows, settings, publish):
    return _lines_18_24(publish, rows, settings)


def _lines_18_24(publish, rows, settings):
    holder = TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tf.TemporaryDirectory(prefix='report')
def export_2(rows, settings, publish):
    return _lines_30_36(publish, rows, settings)


def _lines_30_36(publish, rows, settings):
    holder = tf.TemporaryDirectory(prefix='report')  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.NamedTemporaryFile('w')
def export_3(rows, settings, publish):
    return _lines_42_48(publish, rows, settings)


def _lines_42_48(publish, rows, settings):
    holder = tempfile.NamedTemporaryFile('w')  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = NamedTemporaryFile()
def export_4(rows, settings, publish):
    return _lines_54_60(publish, rows, settings)


def _lines_54_60(publish, rows, settings):
    holder = NamedTemporaryFile()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.TemporaryFile()
def export_5(rows, settings, publish):
    return _lines_66_72(publish, rows, settings)


def _lines_66_72(publish, rows, settings):
    holder = tempfile.TemporaryFile()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tempfile.SpooledTemporaryFile(max_size=10)
def export_6(rows, settings, publish):
    return _lines_78_84(publish, rows, settings)


def _lines_78_84(publish, rows, settings):
    holder = tempfile.SpooledTemporaryFile(max_size=10)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = socket.socket()
def export_7(rows, settings, publish):
    return _lines_90_96(publish, rows, settings)


def _lines_90_96(publish, rows, settings):
    holder = socket.socket()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = socket.create_server(('', 0))
def export_8(rows, settings, publish):
    return _lines_102_108(publish, rows, settings)


def _lines_102_108(publish, rows, settings):
    holder = socket.create_server(('', 0))  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = socket.create_connection(address)
def export_9(rows, settings, publish):
    return _lines_114_120(publish, rows, settings)


def _lines_114_120(publish, rows, settings):
    holder = socket.create_connection(address)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = shared_memory.SharedMemory(create=True, size=10)
def export_10(rows, settings, publish):
    return _lines_126_132(publish, rows, settings)


def _lines_126_132(publish, rows, settings):
    holder = shared_memory.SharedMemory(create=True, size=10)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tkinter.PhotoImage(file=path)
def export_11(rows, settings, publish):
    return _lines_138_144(publish, rows, settings)


def _lines_138_144(publish, rows, settings):
    holder = tkinter.PhotoImage(file=path)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: holder = tempfile.TemporaryDirectory()
# Now: holder = tkinter.StringVar(root)
def export_12(rows, settings, publish):
    return _lines_150_156(publish, rows, settings)


def _lines_150_156(publish, rows, settings):
    holder = tkinter.StringVar(root)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
