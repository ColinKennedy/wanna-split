"""The pair must preserve globals scope and the entire computation.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``labels`` in
bad/reuse_one_helper_at_both_exits_with_different_names_and_a_reused_binding.
"""


# Was: item = item.strip()
# Was: word = word.strip()
# Now: item = clean(item, item)
# Now: word = clean(word, values)
def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_19_24(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = clean(word, values)
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_19_24(raw):
    values = []
    for item in raw.split(","):
        item = clean(item, item)
        if item and item not in values:
            values.append(item)
    return tuple(values)
