"""A later store cannot hide an independent read.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``encode`` in
bad/passes_transform_two_sources_into_the_same_ordered_list.
"""


# Now: data = next(streams)
def encode(properties, streams):
    fields = _lines_12_20(properties)

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = next(streams)
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# WS201
def _lines_12_20(properties):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields


# Now: encoding = next(streams)
def encode_2(properties, streams):
    fields = _lines_41_49(properties)

    for label, part in streams:
        encoding = next(streams)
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


# WS201
def _lines_41_49(properties):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields


# Now: part = next(values)
def encode_3(properties, streams):
    fields = _lines_70_79(properties)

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


# WS201
def _lines_70_79(properties):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        part = next(values)
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields


# Now: encoding = None
def encode_4(properties, streams):
    fields = _lines_99_107(properties)

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
            encoding = None
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# WS201
def _lines_99_107(properties):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields


# Was: handle = part
# Now: continue
def encode_5(properties, streams):
    fields = _lines_129_137(properties)

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            continue
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media


# WS201
def _lines_129_137(properties):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields
