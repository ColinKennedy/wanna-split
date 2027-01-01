"""A second sink an independent action or a live loop result rules out the pair.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``encode`` in
bad/passes_transform_two_sources_into_the_same_ordered_list.
"""


# Was: fields.append(block)
# Now: extra.append(block)
def encode(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        extra.append(block)
    payload, media = serialize(fields)
    return payload, media


# Now: import sink as fields
def encode_2(properties, streams):
    fields = []
    import sink as fields
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: payload, media = serialize(fields)
# Now: payload, media = serialize(other)
def encode_3(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(other)
    return payload, media


# Now: log(label)
def encode_4(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        log(label)
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: block.prepare(encoding)
# Now: handle.prepare(encoding)
def encode_5(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        handle.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: data = handle.read()
# Now: data = handle.pop()
def encode_6(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.pop()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: continue
# Now: return None
def encode_7(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            return None
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: for label, part in streams:
# Now: for label, part in properties:
def encode_8(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in properties:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# Was: payload, media = serialize(fields)
# Now: payload, media = serialize(fields, label)
def encode_9(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields, label)
    return payload, media


# Was: if single(values):
# Now: if (flag := single(values)):
def encode_10(properties, streams):
    fields = []
    for key, values in properties:
        if (flag := single(values)):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media
