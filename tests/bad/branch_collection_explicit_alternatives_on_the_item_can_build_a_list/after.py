"""Explicit alternatives on the item can build a list.

A dispatcher can delegate the whole collection policy for one input shape.
"""


def fields(source):
    if source.structured:
        return _lines_9_15(source)
    return read_fields(source)


# WS205
def _lines_9_15(source):
    chunks: list[str] = []
    for span in source.spans:
        if span.is_scalar:
            chunks.append(span.text)
        else:
            chunks.extend(decode(span))
    return chunks


# Was: chunks: list[str] = []
# Now: chunks: list[str] = list()
def fields_2(source):
    if source.structured:
        return _lines_23_29(source)
    return read_fields(source)


# WS205
def _lines_23_29(source):
    chunks: list[str] = list()
    for span in source.spans:
        if span.is_scalar:
            chunks.append(span.text)
        else:
            chunks.extend(decode(span))
    return chunks


def fields_3(source):
    if not source.structured:
        return read_fields(source)
    else:
        return _lines_37_43(source)


# WS205
def _lines_37_43(source):
    chunks: list[str] = []
    for span in source.spans:
        if span.is_scalar:
            chunks.append(span.text)
        else:
            chunks.extend(decode(span))
    return chunks
