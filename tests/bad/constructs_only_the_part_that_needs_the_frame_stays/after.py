"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.
"""


def show(item):
    label = _lines_12_14(item)
    yield label
    return check(label)


def _lines_12_14(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: yield from label
def show_2(item):
    label = _lines_22_24(item)
    yield from label
    return check(label)


def _lines_22_24(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: await send(label)
async def show_3(item):
    label = _lines_34_36(item)
    await send(label)
    return check(label)


def _lines_34_36(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: async for part in label: send(part)
async def show_4(item):
    label = _lines_46_48(item)
    async for part in label: send(part)
    return check(label)


def _lines_46_48(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: super().show(label)
def show_5(item):
    label = _lines_56_58(item)
    super().show_5(label)
    return check(label)


def _lines_56_58(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: send(__class__, label)
def show_6(item):
    label = _lines_66_68(item)
    send(__class__, label)
    return check(label)


def _lines_66_68(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: send(sys._getframe(1), label)
def show_7(item):
    label = _lines_76_78(item)
    send(sys._getframe(1), label)
    return check(label)


def _lines_76_78(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: warnings.warn(label, stacklevel=2)
def show_8(item):
    label = _lines_86_88(item)
    warnings.warn(label, stacklevel=2)
    return check(label)


def _lines_86_88(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Now: warnings.warn(label, Warning, 2)
def show_9(item):
    label = _lines_96_98(item)
    warnings.warn(label, Warning, 2)
    return check(label)


def _lines_96_98(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
