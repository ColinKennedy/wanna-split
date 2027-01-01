"""A first match can keep the search key and iterables private."""


def select(menu, title):
    selected = _lines_5_8(menu, title)
    return show(selected)


# WS201
def _lines_5_8(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return selected


def select_2(menu, title):
    selected = _lines_13_16(menu, title)
    return show(selected)


# WS201
def _lines_13_16(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=False) if lab.casefold() == wanted), None)
    return selected


def select_3(menu, title):
    selected = _lines_21_24(menu, title)
    return show(selected)


# WS201
def _lines_21_24(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels) if lab.casefold() == wanted), None)
    return selected
