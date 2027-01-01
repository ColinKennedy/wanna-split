"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.

``Was`` compares with ``show`` in
bad/constructs_only_the_part_that_needs_the_frame_stays.
"""


def show(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    yield label  # split
    return check(label)


# Now: yield raw
def show_2(item):
    raw = item.code
    yield raw  # split
    clean = raw.strip()
    label = clean.upper()
    yield label
    return check(label)


# Was: yield label
# Now: yield from label
def show_3(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    yield from label  # split
    return check(label)


# Was: yield label
# Now: yield from raw
# Now: yield from label
def show_4(item):
    raw = item.code
    yield from raw  # split
    clean = raw.strip()
    label = clean.upper()
    yield from label
    return check(label)


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: await send(label)
async def show_5(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    await send(label)  # split
    return check(label)


async def show_6(item):
    raw = item.code
    await send(raw)  # split
    clean = raw.strip()
    label = clean.upper()
    await send(label)
    return check(label)


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: async for part in label: send(part)
async def show_7(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    async for part in label: send(part)  # split
    return check(label)


async def show_8(item):
    raw = item.code
    async for part in raw: send(part)  # split
    clean = raw.strip()
    label = clean.upper()
    async for part in label: send(part)
    return check(label)


# Was: yield label
# Now: super().show(label)
def show_9(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    super().show_9(label)  # split
    return check(label)


# Was: yield label
# Now: super().show(raw)
# Now: super().show(label)
def show_10(item):
    raw = item.code
    super().show_10(raw)  # split
    clean = raw.strip()
    label = clean.upper()
    super().show_10(label)
    return check(label)


# Was: yield label
# Now: send(__class__, label)
def show_11(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    send(__class__, label)  # split
    return check(label)


# Was: yield label
# Now: send(__class__, raw)
# Now: send(__class__, label)
def show_12(item):
    raw = item.code
    send(__class__, raw)  # split
    clean = raw.strip()
    label = clean.upper()
    send(__class__, label)
    return check(label)


# Was: yield label
# Now: send(sys._getframe(1), label)
def show_13(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    send(sys._getframe(1), label)  # split
    return check(label)


# Was: yield label
# Now: send(sys._getframe(1), raw)
# Now: send(sys._getframe(1), label)
def show_14(item):
    raw = item.code
    send(sys._getframe(1), raw)  # split
    clean = raw.strip()
    label = clean.upper()
    send(sys._getframe(1), label)
    return check(label)


# Was: yield label
# Now: warnings.warn(label, stacklevel=2)
def show_15(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    warnings.warn(label, stacklevel=2)  # split
    return check(label)


# Was: yield label
# Now: warnings.warn(raw, stacklevel=2)
# Now: warnings.warn(label, stacklevel=2)
def show_16(item):
    raw = item.code
    warnings.warn(raw, stacklevel=2)  # split
    clean = raw.strip()
    label = clean.upper()
    warnings.warn(label, stacklevel=2)
    return check(label)


# Was: yield label
# Now: warnings.warn(label, Warning, 2)
def show_17(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    warnings.warn(label, Warning, 2)  # split
    return check(label)


# Was: yield label
# Now: warnings.warn(raw, Warning, 2)
# Now: warnings.warn(label, Warning, 2)
def show_18(item):
    raw = item.code
    warnings.warn(raw, Warning, 2)  # split
    clean = raw.strip()
    label = clean.upper()
    warnings.warn(label, Warning, 2)
    return check(label)
