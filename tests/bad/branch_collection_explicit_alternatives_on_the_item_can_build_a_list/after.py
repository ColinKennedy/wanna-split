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
