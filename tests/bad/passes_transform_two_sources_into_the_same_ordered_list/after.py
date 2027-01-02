"""Transform two sources into the same ordered list.

Each pass keeps its position, iteration order and updates to shared data.
"""


def encode(properties, streams):
    fields = []
    _lines_9_16(fields, properties)

    _lines_18_29(fields, streams)
    payload, media = serialize(fields)
    return payload, media


# WS209
def _lines_9_16(fields, properties):
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))


# WS209
def _lines_18_29(fields, streams):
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
