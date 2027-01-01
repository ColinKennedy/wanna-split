"""Every alternative must collect a value from the same item.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Was: names.add(group.title)
# Now: names.add(DEFAULT)
def labels(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(DEFAULT)
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.update(expand(group, recursive=True))
# Now: names.update(group.aliases)
def labels_2(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(group.aliases)
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.update(expand(group, recursive=True))
# Now: names.update(expand(names))
def labels_3(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(expand(names))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.update(expand(group, recursive=True))
# Now: batch.update(expand(group, recursive=True))
def labels_4(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                batch.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.update(expand(group, recursive=True))
# Now: names.remove(expand(group, recursive=True))
def labels_5(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.remove(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.add(group.title)
# Now: names.add(expand(group, recursive=True))
def labels_6(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(expand(group, recursive=True))
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: except AttributeError:
# Now: except:
def labels_7(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Now: audit(group)
def labels_8(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                audit(group)
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names.add(group.title)
# Now: names.add(filter_names(names, group))
def labels_9(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(filter_names(names, group))
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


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
