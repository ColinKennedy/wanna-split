"""Explicit alternatives on the item can build a list.

A dispatcher can delegate the whole collection policy for one input shape.
"""


def fields(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)
