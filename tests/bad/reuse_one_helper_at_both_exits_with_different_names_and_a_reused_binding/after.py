"""One helper at both exits with different names and a reused binding.

The same terminal computation can be named once and called in two places.
"""


def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        return _lines_12_17(raw)
    for key, values in groups:
        if key != selected:
            continue
        return _lines_21_26(values)
    return default()


# WS210
def _lines_12_17(raw):
    values = []
    for item in raw.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return tuple(values)


# WS210
def _lines_21_26(values):
    labels_out = []
    for word in values.split(","):
        word = word.strip()
        if word and word not in labels_out:
            labels_out.append(word)
    return tuple(labels_out)
