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
    folder = _lines_18_22(settings)
    publish(folder, rows)
    return len(rows)


def _lines_18_22(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    holder.cleanup()  # split
    return folder


# Was: os.mkdir(folder)
# Now: holder.cleanup()
def export_2(rows, settings, publish):
    folder, holder = _lines_30_33(settings)
    holder.cleanup()
    publish(folder, rows)
    return len(rows)


def _lines_30_33(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: del holder
def export_3(rows, settings, publish):
    folder = _lines_42_46(settings)
    publish(folder, rows)
    return len(rows)


def _lines_42_46(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    del holder  # split
    return folder


# Was: os.mkdir(folder)
# Now: del holder
def export_4(rows, settings, publish):
    folder, holder = _lines_54_57(settings)
    del holder
    publish(folder, rows)
    return len(rows)


def _lines_54_57(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: describe(holder.detach())
def export_5(rows, settings, publish):
    folder = _lines_66_70(settings)
    publish(folder, rows)
    return len(rows)


def _lines_66_70(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    describe(holder.detach())  # split
    return folder


# Was: os.mkdir(folder)
# Now: describe(holder.detach())
def export_6(rows, settings, publish):
    folder, holder = _lines_78_81(settings)
    describe(holder.detach())
    publish(folder, rows)
    return len(rows)


def _lines_78_81(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: slug = describe(holder.detach())
def export_7(rows, settings, publish):
    folder = _lines_90_94(settings)
    publish(folder, rows)
    return len(rows)


def _lines_90_94(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    slug = describe(holder.detach())  # split
    return folder


# Was: os.mkdir(folder)
# Now: slug = describe(holder.detach())
def export_8(rows, settings, publish):
    folder, holder = _lines_102_105(settings)
    slug = describe(holder.detach())
    publish(folder, rows)
    return len(rows)


def _lines_102_105(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


def export_9(rows, settings, publish):
    folder = _lines_112_119(settings)
    publish(folder, rows)
    return len(rows)


def _lines_112_119(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    try:
        holder.cleanup()
    finally:
        check(folder)  # split
    return folder


def export_10(rows, settings, publish):
    folder, holder = _lines_125_128(settings)
    try:
        holder.cleanup()
    finally:
        check(folder)
    publish(folder, rows)
    return len(rows)


def _lines_125_128(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


def export_11(rows, settings, publish):
    folder, holder = _lines_138_141(settings)
    try:
        holder.cleanup()
    except OSError:
        pass
    publish(folder, rows)
    return len(rows)


def _lines_138_141(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: with holder:
# Now: os.mkdir(folder)
def export_12(rows, settings, publish):
    folder = _lines_154_159(settings)
    publish(folder, rows)
    return len(rows)


def _lines_154_159(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with holder:
        os.mkdir(folder)  # split
    return folder


# Was: os.mkdir(folder)
# Now: with holder:
# Now: os.mkdir(folder)
def export_13(rows, settings, publish):
    folder, holder = _lines_168_171(settings)
    with holder:
        os.mkdir(folder)
    publish(folder, rows)
    return len(rows)


def _lines_168_171(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: with contextlib.closing(holder):
# Now: pass
def export_14(rows, settings, publish):
    folder = _lines_182_187(settings)
    publish(folder, rows)
    return len(rows)


def _lines_182_187(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with contextlib.closing(holder):
        pass  # split
    return folder


# Was: os.mkdir(folder)
# Now: with contextlib.closing(holder):
# Now: pass
def export_15(rows, settings, publish):
    folder, holder = _lines_196_199(settings)
    with contextlib.closing(holder):
        pass
    publish(folder, rows)
    return len(rows)


def _lines_196_199(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


def export_16(rows, settings, publish):
    folder = _lines_207_214(settings)
    publish(folder, rows)
    return len(rows)


def _lines_207_214(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    try:
        check(folder)
    finally:
        holder.cleanup()  # split
    return folder


def export_17(rows, settings, publish):
    folder, holder = _lines_220_223(settings)
    try:
        check(folder)
    finally:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)


def _lines_220_223(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: with settings:
# Now: holder.cleanup()
def export_18(rows, settings, publish):
    folder = _lines_236_241(settings)
    publish(folder, rows)
    return len(rows)


def _lines_236_241(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)
    with settings:
        holder.cleanup()  # split
    return folder


# Was: os.mkdir(folder)
# Now: with settings:
# Now: holder.cleanup()
def export_19(rows, settings, publish):
    folder, holder = _lines_250_253(settings)
    with settings:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)


def _lines_250_253(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: holder.refresh()
def export_20(rows, settings, publish):
    folder, holder = _lines_263_266(settings)
    holder.refresh()
    publish(folder, rows)
    return len(rows)


def _lines_263_266(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)


# Was: os.mkdir(folder)
# Now: if folder:
# Now: holder.cleanup()
def export_21(rows, settings, publish):
    folder, holder = _lines_276_279(settings)
    if folder:
        holder.cleanup()
    publish(folder, rows)
    return len(rows)


def _lines_276_279(settings):
    holder = tempfile.TemporaryDirectory()  # split
    root = holder.name
    slug = settings['title'].strip()
    folder = os.path.join(root, slug)  # split
    return (folder, holder)
