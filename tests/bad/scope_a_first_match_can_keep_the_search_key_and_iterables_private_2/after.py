"""A first match can keep the search key and iterables private."""


def select(menu, title):
    selected = _lines_5_8(menu, title)
    return show(selected)


# WS201
def _lines_5_8(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=False) if lab.casefold() == wanted), None)
    return selected
