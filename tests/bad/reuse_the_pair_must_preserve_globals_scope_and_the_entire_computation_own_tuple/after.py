"""The pair must preserve globals scope and the entire computation.

The same terminal computation can be named once and called in two places.
"""


tuple = convert
def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_13_18(raw)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = clean(word)
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()


# WS205
def _lines_13_18(raw):
    values = []
    for item in raw.split(","):
        item = clean(item)
        if item and item not in values:
            values.append(item)
    return tuple(values)
