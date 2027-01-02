"""A second sink an independent action or a live loop result rules out the pair.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``encode`` in
bad/passes_transform_two_sources_into_the_same_ordered_list.
"""


# Was: fields.append(block)
# Now: extra.append(block)
def encode(properties, streams):
    fields = _lines_13_21(properties)

    _lines_23_34(streams)
    payload, media = serialize(fields)
    return payload, media


# WS201
def _lines_13_21(properties):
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


# WS208
def _lines_23_34(streams):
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
