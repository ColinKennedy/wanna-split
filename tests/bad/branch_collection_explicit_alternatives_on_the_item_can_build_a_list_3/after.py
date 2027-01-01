"""Explicit alternatives on the item can build a list.

A dispatcher can delegate the whole collection policy for one input shape.
"""


def fields(source):
    if not source.structured:
        return read_fields(source)
    else:
        return _lines_11_17(source)


# WS205
def _lines_11_17(source):
    chunks: list[str] = []
    for span in source.spans:
        if span.is_scalar:
            chunks.append(span.text)
        else:
            chunks.extend(decode(span))
    return chunks
