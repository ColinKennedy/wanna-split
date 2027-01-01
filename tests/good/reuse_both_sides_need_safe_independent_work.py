"""Both sides need safe independent work.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``labels`` in
bad/reuse_one_helper_at_both_exits_with_different_names_and_a_reused_binding.
"""


# Was: return tuple()
# Now: return tuple(item)
def labels(raw, selected):
    def default():
        return tuple(item)
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = item.strip()
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# Was: return tuple()
# Now: return tuple(values)
def labels_2(raw, selected):
    def default():
        return tuple(values)
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = item.strip()
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# Was: return default()
# Now: return item
def labels_3(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = item.strip()
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return item
