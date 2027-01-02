"""Require a separate decision and a whole branch.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Was: if span.is_scalar:
# Now: if source.prefer_text:
def fields(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if source.prefer_text:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)
