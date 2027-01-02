"""Require a separate decision and a whole branch.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Now: audit(source)
def fields(source):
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
