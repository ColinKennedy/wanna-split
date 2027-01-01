"""A second sink an independent action or a live loop result rules out the pair.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``encode`` in
bad/passes_transform_two_sources_into_the_same_ordered_list.
"""


# Now: import sink as fields
def encode(properties, streams):
    fields = []
    fields = _lines_13_21(properties)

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
def _lines_13_21(properties):
    import sink as fields
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))
    return fields
