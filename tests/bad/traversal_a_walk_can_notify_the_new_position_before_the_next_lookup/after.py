"""A walk can notify the new position before the next lookup.

One walk can produce a trail, the next search location and a final match.
"""


def browse(root, names, service):
    path, position, result = _lines_8_20(names, root, service)
    if result is None:
        return empty()
    return show(position, result, path)


# WS213
def _lines_8_20(names, root, service):
    position = root
    result = None
    path = []
    for part in names:
        item = service.find(position, part)
        if item is None:
            raise ValueError(part, path)
        result = item
        path.append(item.name)
        child = item.group()
        if child is not None:
            child.prepare.emit()
            position = child
    return (path, position, result)
