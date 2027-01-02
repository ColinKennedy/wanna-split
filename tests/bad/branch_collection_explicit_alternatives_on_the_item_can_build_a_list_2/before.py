"""Explicit alternatives on the item can build a list.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Was: chunks: list[str] = []
# Now: chunks: list[str] = list()
def fields(source):
    if source.structured:
        chunks: list[str] = list()
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)
