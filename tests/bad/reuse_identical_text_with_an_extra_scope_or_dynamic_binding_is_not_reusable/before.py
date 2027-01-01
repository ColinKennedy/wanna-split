"""Identical text with an extra scope or dynamic binding is not reusable.

The same terminal computation can be named once and called in two places.
"""


def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = clean(item, [x for x in item])
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for item in values.split(","):
            item = clean(item, [x for x in item])
            if item and item not in labels_out:
                labels_out.append(item)
        return tuple(labels_out)
    return default()


def labels_2(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = clean(item, (item := item.strip()))
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for item in values.split(","):
            item = clean(item, (item := item.strip()))
            if item and item not in labels_out:
                labels_out.append(item)
        return tuple(labels_out)
    return default()


def labels_3(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = f'{item=}'
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for item in values.split(","):
            item = f'{item=}'
            if item and item not in labels_out:
                labels_out.append(item)
        return tuple(labels_out)
    return default()
