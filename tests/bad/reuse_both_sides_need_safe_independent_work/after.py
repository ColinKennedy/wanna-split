"""Both sides need safe independent work.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``labels`` in
bad/reuse_one_helper_at_both_exits_with_different_names_and_a_reused_binding.
"""


# Was: word = word.strip()
# Now: word = labels(word, selected)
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
            word = labels(word, selected)
            if word and word not in labels_out:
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


# Was: labels_out = []
# Now: trace(); labels_out = []
def labels_2(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_42_47(raw)
    for key, values in groups:
        if key != selected:
            continue
        trace(); labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_42_47(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Now: trace()
def labels_3(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_66_71(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
        trace()
    return default()


# WS205
def _lines_66_71(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: return tuple(labels_out)
# Now: return tuple(labels_out) if word else None
def labels_4(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_92_97(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out) if word else None
    return default()


# WS205
def _lines_92_97(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)
