"""Require a separate decision and a whole branch.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


def _fields(source):
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks


# Was: if source.structured:
# Now: if ENABLED:
def fields(source):
    if ENABLED:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)


# Was: return read_fields(source)
# Now: return []
def fields_2(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return []


# Was: return read_fields(source)
# Now: return source
def fields_3(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return source


# Now: audit(source)
def fields_4(source):
    if source.structured:
        audit(source)
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)


# Was: return chunks
# Now: return tuple(chunks)
def fields_5(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return tuple(chunks)
    return read_fields(source)


# Was: if span.is_scalar:
# Now: if source.prefer_text:
def fields_6(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if source.prefer_text:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)
