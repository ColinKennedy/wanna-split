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
    holder = tkinter.StringVar(root)  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    os.mkdir(folder)
    publish(folder, rows)
    return len(rows)
