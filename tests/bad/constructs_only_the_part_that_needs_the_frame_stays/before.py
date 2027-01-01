"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.
"""


def show(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    yield label
    return check(label)


# Was: yield label
# Now: yield from label
def show_2(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    yield from label
    return check(label)


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: await send(label)
async def show_3(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    await send(label)
    return check(label)


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: async for part in label: send(part)
async def show_4(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    async for part in label: send(part)
    return check(label)


# Was: yield label
# Now: super().show(label)
def show_5(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    super().show_5(label)
    return check(label)


# Was: yield label
# Now: send(__class__, label)
def show_6(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    send(__class__, label)
    return check(label)


# Was: yield label
# Now: send(sys._getframe(1), label)
def show_7(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    send(sys._getframe(1), label)
    return check(label)


# Was: yield label
# Now: warnings.warn(label, stacklevel=2)
def show_8(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    warnings.warn(label, stacklevel=2)
    return check(label)


# Was: yield label
# Now: warnings.warn(label, Warning, 2)
def show_9(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    warnings.warn(label, Warning, 2)
    return check(label)
