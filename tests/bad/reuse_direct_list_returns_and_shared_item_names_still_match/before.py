"""Direct list returns and shared item names still match.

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
        return values
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for item in values.split(","):
            item = item.strip()
            if item and item not in labels_out:
                labels_out.append(item)
        return labels_out
    return default()
