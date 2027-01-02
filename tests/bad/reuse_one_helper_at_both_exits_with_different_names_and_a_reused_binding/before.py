"""One helper at both exits with different names and a reused binding.

The same terminal computation can be named once and called in two places.
"""


def labels(raw, selected):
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
    return default()
