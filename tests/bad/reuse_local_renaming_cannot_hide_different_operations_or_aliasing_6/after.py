"""Local renaming cannot hide different operations or aliasing.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``labels`` in
bad/reuse_one_helper_at_both_exits_with_different_names_and_a_reused_binding.
"""


# Was: if word and word not in labels_out:
# Now: if word not in labels_out and word:
def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_17_22(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word not in labels_out and word:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_17_22(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)
