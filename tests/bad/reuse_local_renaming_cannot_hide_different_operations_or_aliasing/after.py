"""Local renaming cannot hide different operations or aliasing.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``labels`` in
bad/reuse_one_helper_at_both_exits_with_different_names_and_a_reused_binding.
"""


# Was: for word in values.split(","):
# Now: for word in values.split(";"):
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
        for word in values.split(";"):
            word = word.strip()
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


# Was: word = word.strip()
# Now: word = word.lstrip()
def labels_2(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_42_47(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.lstrip()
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


# Was: return tuple(labels_out)
# Now: return list(labels_out)
def labels_3(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_67_72(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return list(labels_out)
    return default()


# WS205
def _lines_67_72(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: if word and word not in labels_out:
# Now: if word and word in labels_out:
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
            if word and word in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_92_97(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: if word and word not in labels_out:
# Now: if word or word not in labels_out:
def labels_5(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_117_122(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word or word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_117_122(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: if word and word not in labels_out:
# Now: if word not in labels_out and word:
def labels_6(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_142_147(raw)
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
def _lines_142_147(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: if word and word not in labels_out:
# Now: if word and values not in labels_out:
def labels_7(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_167_172(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and values not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_167_172(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: labels_out.append(word)
# Now: labels_out.append(values)
def labels_8(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_192_197(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(values)
        return tuple(labels_out)
    return default()


# WS205
def _lines_192_197(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: word = word.strip()
# Now: word = normalize(word)
def labels_9(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_217_222(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = normalize(word)
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_217_222(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# Was: labels_out = []
# Now: labels_out = values
def labels_10(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_242_247(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = values
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_242_247(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)
