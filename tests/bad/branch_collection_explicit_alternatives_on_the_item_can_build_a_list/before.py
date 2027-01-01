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


# Was: chunks: list[str] = []
# Now: chunks: list[str] = list()
def fields_2(source):
    if source.structured:
        chunks: list[str] = list()
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)


def fields_3(source):
    if not source.structured:
        return read_fields(source)
    else:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
