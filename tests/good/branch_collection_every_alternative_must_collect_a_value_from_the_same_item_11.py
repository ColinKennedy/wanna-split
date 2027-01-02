"""Every alternative must collect a value from the same item.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Was: chunks.extend(decode(span))
# Now: chunks.extend(decode([span for span in source.extra]))
def fields(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode([span for span in source.extra]))
        return chunks
    return read_fields(source)
