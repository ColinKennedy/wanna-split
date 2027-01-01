"""A first match can read an explicit parameter in its filter."""


def choose(menu, minimum):
    selected = _lines_5_7(menu, minimum)
    return show(selected)


# WS201
def _lines_5_7(menu, minimum):
    section = menu.active
    items = section.items
    selected = next(item for item in items if item.visible if item.score > minimum)
    return selected


def choose_2(menu, minimum):
    selected = _lines_12_14(menu, minimum)
    return show(selected)


# WS201
def _lines_12_14(menu, minimum):
    section = menu.active
    items = section.items
    selected = next((item for item in items if item.visible if item.score > minimum), 0)
    return selected
