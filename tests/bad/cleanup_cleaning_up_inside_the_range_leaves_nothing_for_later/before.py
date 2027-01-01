"""Cleaning up inside the range leaves nothing for later.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

A caller that still cleans up has to get the object back.

``Was`` compares with ``export`` in
bad/cleanup_a_helper_cannot_hide_a_temporary_folder_that_the_caller_still_uses.
"""


# Was: os.mkdir(folder)
# Now: holder.cleanup()
def export(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    holder.cleanup()  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: holder.cleanup()
def export_2(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    holder.cleanup()
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: del holder
def export_3(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    del holder  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: del holder
def export_4(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    del holder
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: describe(holder.detach())
def export_5(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    describe(holder.detach())  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: describe(holder.detach())
def export_6(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    describe(holder.detach())
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: slug = describe(holder.detach())
def export_7(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    slug = describe(holder.detach())  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: slug = describe(holder.detach())
def export_8(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    slug = describe(holder.detach())
    publish(folder, rows)
    return len(rows)


def export_9(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    try:
        holder.cleanup()
    finally:
        check(folder)  # split
    publish(folder, rows)
    return len(rows)


def export_10(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    try:
        holder.cleanup()
    finally:
        check(folder)
    publish(folder, rows)
    return len(rows)


def export_11(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    try:
        holder.cleanup()
    except OSError:
        pass
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with holder:
# Now: os.mkdir(folder)
def export_12(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with holder:
        os.mkdir(folder)  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with holder:
# Now: os.mkdir(folder)
def export_13(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    with holder:
        os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with contextlib.closing(holder):
# Now: pass
def export_14(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with contextlib.closing(holder):
        pass  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with contextlib.closing(holder):
# Now: pass
def export_15(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    with contextlib.closing(holder):
        pass
    publish(folder, rows)
    return len(rows)


def export_16(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    try:
        check(folder)
    finally:
        holder.cleanup()  # split
    publish(folder, rows)
    return len(rows)


def export_17(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    try:
        check(folder)
    finally:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with settings:
# Now: holder.cleanup()
def export_18(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with settings:
        holder.cleanup()  # split
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: with settings:
# Now: holder.cleanup()
def export_19(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    with settings:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: holder.refresh()
def export_20(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    holder.refresh()
    publish(folder, rows)
    return len(rows)


# Was: os.mkdir(folder)
# Now: if folder:
# Now: holder.cleanup()
def export_21(rows, settings, publish):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    if folder:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)
